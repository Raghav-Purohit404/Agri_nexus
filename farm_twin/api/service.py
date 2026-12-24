"""Database-backed API application service for the Python-only first-edition API."""

from __future__ import annotations

from contextvars import ContextVar
from datetime import date, datetime, timezone
import hashlib
import json
import base64
from typing import Any, Callable
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from farm_twin.api.jobs import PostgresJobQueue
from farm_twin.core.provenance import ValueSource
from farm_twin.db.models import (
    ApiIdempotencyORM, CalibrationRunORM, ObservationORM, PlotORM,
    PropertyORM, RecommendationORM, ScenarioORM, VariableDefORM,
)
from farm_twin.db.repositories import (
    ApprovalRepo, AuditRepo, DocumentUploadRepo, ObservationRepo, OutcomeRepo, PlotRepo, PropertyRepo,
    RecommendationRepo,
)
from farm_twin.domain.property_plot import LandUse, Plot, Property
from farm_twin.domain.scenario import Scenario
from farm_twin.gis.plot_geometry import area_m2, pick_local_epsg, validate_plot


class APIServiceError(Exception):
    """Expected API failure that carries an HTTP status without leaking DB internals."""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code


class SQLApplicationService:
    """Application boundary; all writes are transaction-scoped and all science remains injected."""

    READ_ROLES = {"VIEWER", "FARMER", "AGRONOMIST_ADVISOR", "ADMIN"}

    def __init__(
        self,
        session_factory: Callable[[], Session],
        *,
        authenticate_token: Callable[[str], dict[str, Any] | None] | None = None,
        model_registry: Any | None = None,
        providers: dict[str, Any] | None = None,
        job_handlers: dict[str, Callable[..., Any]] | None = None,
        upload_ingestor: Callable[[str | None, bytes, str], dict[str, Any]] | None = None,
        upload_scanner: Callable[[bytes, str | None, str], bool] | None = None,
        demo_login: Callable[[str, str], dict[str, Any] | None] | None = None,
        coach_today_handler: Callable[[dict[str, Any], Any], Any] | None = None,
        agent_stream_handler: Callable[[dict[str, Any], Any], Any] | None = None,
    ) -> None:
        self.session_factory = session_factory
        self.authenticate_token = authenticate_token
        self.model_registry = model_registry
        self.providers = providers or {}
        self.job_handlers = job_handlers or {}
        self.upload_ingestor = upload_ingestor
        self.upload_scanner = upload_scanner
        self.demo_login_handler = demo_login
        self.coach_today_handler = coach_today_handler
        self.agent_stream_handler = agent_stream_handler
        self._principal: ContextVar[dict[str, Any] | None] = ContextVar("farm_twin_principal", default=None)

    def login_demo(self, username: str, password: str) -> dict[str, Any] | None:
        if self.demo_login_handler is None:
            return None
        return self.demo_login_handler(username, password)

    def coach_today(self, payload: dict[str, Any], principal: Any) -> Any:
        if self.coach_today_handler is None:
            raise APIServiceError(503, "coach Today adapter is not configured")
        return self.coach_today_handler(payload, principal)

    def stream_agent(self, payload: dict[str, Any], principal: Any) -> Any:
        if self.agent_stream_handler is None:
            raise APIServiceError(503, "agent chat adapter is not configured")
        return self.agent_stream_handler(payload, principal)

    def authenticate(self, bearer_token: str) -> dict[str, Any] | None:
        if self.authenticate_token is None:
            return None
        principal = self.authenticate_token(bearer_token)
        if not principal or not principal.get("sub"):
            return None
        self._principal.set(principal)
        return principal

    def authorize(self, principal: Any, operation: str, resource: dict[str, Any]) -> bool:
        identity = principal if isinstance(principal, dict) else {}
        roles = set(identity.get("roles", []))
        if not roles.intersection(self.READ_ROLES):
            return False
        if operation in {"recommendation_approve", "recommendation_reject", "recommendation_modify"}:
            if not roles.intersection({"FARMER", "ADMIN"}):
                return False
        if operation.startswith("calibration_") and operation != "calibration_status" and "ADMIN" not in roles:
            return False
        if operation in {"properties_create", "plots_create", "plot_update", "plot_delete", "observations_create", "outcome_create", "document_upload",
                         "scenarios_create", "scenario_update", "scenario_delete", "scenario_run",
                         "document_delete", "document_review", "privacy_consent", "privacy_delete",
                         "simulate", "optimize", "research_submit", "research_import", "research_snapshot",
                         "research_execution", "research_cancel", "research_resume"} and not roles.intersection({"FARMER", "ADMIN", "AGRONOMIST_ADVISOR"}):
            return False
        permitted = identity.get("property_ids", [])
        property_id = resource.get("property_id")
        if not property_id and resource.get("plot_id"):
            with self.session_factory() as session:
                from sqlalchemy import select
                plot = session.scalar(select(PlotORM.property_id).where(PlotORM.id == self._uuid(resource["plot_id"])))
                property_id = str(plot) if plot else None
        if not property_id and resource.get("scenario_id"):
            with self.session_factory() as session:
                scenario = session.get(ScenarioORM, self._uuid(resource["scenario_id"]))
                property_id = str(scenario.property_id) if scenario else None
        normalized_permitted = {str(item).removeprefix("property_") for item in permitted}
        if property_id and "*" not in permitted and str(property_id).removeprefix("property_") not in normalized_permitted and "ADMIN" not in roles:
            return False
        return True

    def scan_upload(self, data: bytes, filename: str | None, content_type: str) -> bool:
        if self.upload_scanner is None:
            return False
        return bool(self.upload_scanner(data, filename, content_type))

    def ingest_soil_report(self, filename: str | None, data: bytes, content_type: str) -> dict[str, Any]:
        if self.upload_ingestor is None:
            raise APIServiceError(503, "soil-report parser/storage adapter is not configured")
        return self.upload_ingestor(filename, data, content_type)

    def store_documents(self, documents: list[dict[str, Any]], principal: dict[str, Any]) -> list[dict[str, Any]]:
        """Store a fully validated file batch atomically with category and provenance metadata."""
        from farm_twin.db.models import PlotORM, PropertyORM
        from farm_twin.db.models import ConsentEventORM

        actor = str(principal["sub"])
        prepared = []
        for document in documents:
            metadata = document["metadata"]
            property_id = self._uuid(str(metadata["property_id"]))
            plot_id = self._uuid(str(metadata["plot_id"])) if metadata.get("plot_id") else None
            try:
                start = date.fromisoformat(metadata["observation_start"]) if metadata.get("observation_start") else None
                end = date.fromisoformat(metadata["observation_end"]) if metadata.get("observation_end") else None
            except ValueError as exc:
                raise APIServiceError(422, "observation dates must use YYYY-MM-DD") from exc
            if start and end and start > end:
                raise APIServiceError(422, "observation_start must not be after observation_end")
            content = document["content"]
            prepared.append({
                "id": uuid4(), "owner_id": actor, "property_id": property_id, "plot_id": plot_id,
                "category": str(metadata["category"]), "filename": document["filename"][:255],
                "content_type": document["content_type"], "content_sha256": hashlib.sha256(content).hexdigest(),
                "content_bytes": content, "byte_size": len(content), "source": str(metadata.get("source") or "")[:500] or None,
                "observation_start": start, "observation_end": end, "provenance": "IMPORTED",
                "processing_status": "PENDING_PARSER", "validation_status": "PENDING_REVIEW", "metadata_json": {},
            })
        with self.session_factory() as session, session.begin():
            consent = session.scalar(select(ConsentEventORM).where(
                ConsentEventORM.user_id == actor, ConsentEventORM.purpose == "farm_document_processing"
            ).order_by(ConsentEventORM.recorded_at.desc(), ConsentEventORM.id.desc()).limit(1))
            if consent is None or not consent.granted:
                raise APIServiceError(403, "active farm_document_processing consent is required before document storage")
            for values in prepared:
                if session.get(PropertyORM, values["property_id"]) is None:
                    raise APIServiceError(404, "property not found")
                if values["plot_id"]:
                    plot = session.get(PlotORM, values["plot_id"])
                    if plot is None or plot.property_id != values["property_id"]:
                        raise APIServiceError(422, "plot does not belong to the selected property")
            repository = DocumentUploadRepo(session)
            results = []
            for values in prepared:
                response = repository.create(values)
                if not response["duplicate"]:
                    AuditRepo(session).append(actor, "document.upload", "document", response["id"], None,
                                              {"property_id": response["property_id"], "plot_id": response["plot_id"],
                                               "category": response["category"], "content_sha256": response["content_sha256"]})
                results.append(response)
            return results

    def list_property_documents(self, property_id: str) -> list[dict[str, Any]]:
        from farm_twin.db.models import PropertyORM

        identifier = self._uuid(property_id)
        with self.session_factory() as session:
            property_row = session.get(PropertyORM, identifier)
            if property_row is None or property_row.deleted_at is not None:
                raise APIServiceError(404, "property not found")
            return DocumentUploadRepo(session).list_for_property(identifier)

    def consume_rate_limit(self, key: str, *, now: datetime, window_seconds: int, maximum: int) -> bool:
        """Atomically increment a shared fixed-window counter in Postgres."""
        from sqlalchemy.dialects.postgresql import insert
        from farm_twin.db.models import RateLimitBucketORM

        epoch = int(now.timestamp())
        window_start = datetime.fromtimestamp(epoch - epoch % window_seconds, tz=timezone.utc)
        upsert_statement = insert(RateLimitBucketORM).values(bucket_key=key, window_start=window_start, count=1).on_conflict_do_update(
            index_elements=[RateLimitBucketORM.bucket_key, RateLimitBucketORM.window_start],
            set_={"count": RateLimitBucketORM.count + 1},
        ).returning(RateLimitBucketORM.count)
        with self.session_factory() as session, session.begin():
            count = session.scalar(upsert_statement)
            return int(count or 0) <= maximum

    def privacy_export(self, actor: str) -> dict[str, Any]:
        """Export the caller's farm records and original uploaded bytes as base64."""
        from farm_twin.db.models import DocumentUploadORM, ObservationORM, PlotORM, PropertyORM
        from farm_twin.db.mlops_repositories import PostgresConsentLedger
        from sqlalchemy import or_
        from geoalchemy2.shape import to_shape
        from shapely.geometry import mapping
        with self.session_factory() as session:
            properties = list(session.scalars(select(PropertyORM).where(PropertyORM.owner_id == actor).order_by(PropertyORM.id)))
            property_ids = [row.id for row in properties]
            plots = list(session.scalars(select(PlotORM).where(PlotORM.property_id.in_(property_ids)).order_by(PlotORM.id))) if property_ids else []
            plot_ids = [row.id for row in plots]
            observations = list(session.scalars(select(ObservationORM).where(ObservationORM.plot_id.in_(plot_ids)).order_by(ObservationORM.observed_at))) if plot_ids else []
            document_filter = or_(DocumentUploadORM.owner_id == actor, DocumentUploadORM.property_id.in_(property_ids)) if property_ids else DocumentUploadORM.owner_id == actor
            documents = list(session.scalars(select(DocumentUploadORM).where(document_filter).order_by(DocumentUploadORM.created_at)))
            return {
                "user_id": actor,
                "profile": PostgresConsentLedger(session).export_user_data(actor),
                "properties": [{"id": str(row.id), "name": row.name, "country_iso": row.country_iso, "region_code": row.region_code,
                                "reference_point_wgs84": list(to_shape(row.ref_point).coords)[0] if row.ref_point is not None else None,
                                "metadata": row.metadata_json} for row in properties],
                "plots": [{"id": str(row.id), "property_id": str(row.property_id), "name": row.name,
                           "geometry_wgs84": mapping(to_shape(row.geom)) if row.geom is not None else None,
                           "geometry_crs": "EPSG:4326" if row.geom is not None else None,
                           "area_m2": row.area_m2, "metadata": row.metadata_json, "deleted": row.deleted_at is not None} for row in plots],
                "observations": [{"id": str(row.id), "plot_id": str(row.plot_id), "variable": row.variable, "value": row.value,
                                  "unit": row.unit, "source": row.source, "observed_at": row.observed_at.isoformat()} for row in observations],
                "documents": [{**DocumentUploadRepo._public(row), "content_base64": base64.b64encode(row.content_bytes).decode("ascii")} for row in documents],
            }

    def privacy_delete(self, actor: str) -> dict[str, Any]:
        """Delete user data and owned farms; preserve append-only consent/audit evidence."""
        from sqlalchemy import delete, or_, select
        from farm_twin.db.models import AuditLogORM, DocumentUploadORM, ObservationORM, PlotORM, PropertyORM
        from farm_twin.db.mlops_repositories import PostgresConsentLedger
        from datetime import datetime, timezone
        with self.session_factory() as session, session.begin():
            before = self.privacy_export(actor)
            properties = list(session.scalars(select(PropertyORM).where(PropertyORM.owner_id == actor)))
            property_ids = [row.id for row in properties]
            plots = list(session.scalars(select(PlotORM).where(PlotORM.property_id.in_(property_ids)))) if property_ids else []
            plot_ids = [row.id for row in plots]
            observation_filter = or_(ObservationORM.plot_id.in_(plot_ids), ObservationORM.property_id.in_(property_ids))
            referenced_observations = list(session.execute(select(ObservationORM.plot_id, ObservationORM.property_id).where(
                observation_filter
            ))) if plot_ids or property_ids else []
            observed_plot_ids = {row.plot_id for row in referenced_observations if row.plot_id is not None}
            observed_property_ids = {row.property_id for row in referenced_observations if row.property_id is not None}
            property_ids_with_observations = observed_property_ids | {plot.property_id for plot in plots if plot.id in observed_plot_ids}
            PostgresConsentLedger(session).delete_user_data(actor)
            session.execute(delete(DocumentUploadORM).where(DocumentUploadORM.owner_id == actor))
            erased_at = datetime.now(timezone.utc)
            for prop in properties:
                prop_plots = [plot for plot in plots if plot.property_id == prop.id]
                for plot in prop_plots:
                    if plot.id in observed_plot_ids:
                        plot.name, plot.geom, plot.area_m2 = "Deleted plot", None, None
                        plot.elevation_m = plot.slope_deg = plot.aspect_deg = None
                        plot.metadata_json, plot.deleted_at = {}, erased_at
                    else:
                        session.delete(plot)
                if prop.id in property_ids_with_observations:
                    prop.name, prop.owner_id, prop.ref_point = "Deleted farm", None, None
                    prop.region_code, prop.metadata_json, prop.deleted_at = None, {}, erased_at
                else:
                    session.delete(prop)
            session.add(AuditLogORM(actor=actor, action="privacy.delete", entity="user", entity_id=None,
                                    before={"property_count": len(before["properties"]), "document_count": len(before["documents"])},
                                    after={"deleted": True, "spatial_tombstones": len(property_ids_with_observations)}))
        return {"deleted": True, "spatial_tombstones": len(property_ids_with_observations),
                "retained": ["append-only audit record", "consent history", "deletion tombstone", "append-only observations detached from location"]}

    def record_privacy_consent(self, actor: str, *, purpose: str, granted: bool) -> dict[str, Any]:
        from farm_twin.db.mlops_repositories import PostgresConsentLedger
        from farm_twin.db.models import AuditLogORM
        with self.session_factory() as session, session.begin():
            PostgresConsentLedger(session).record_consent(actor, purpose=purpose, granted=granted)
            session.add(AuditLogORM(actor=actor, action="privacy.consent", entity="user", entity_id=None,
                                    after={"purpose": purpose, "granted": granted}))
        return {"purpose": purpose, "granted": granted}

    def delete_document(self, document_id: str, actor: str) -> dict[str, Any]:
        from farm_twin.db.models import DocumentUploadORM
        with self.session_factory() as session, session.begin():
            row = session.get(DocumentUploadORM, self._uuid(document_id))
            if row is None or row.owner_id != actor:
                raise APIServiceError(404, "document not found")
            public = DocumentUploadRepo._public(row)
            AuditRepo(session).append(actor, "document.delete", "document", f"document_{row.id}",
                                      {"category": row.category, "content_sha256": row.content_sha256}, {"deleted": True})
            session.delete(row)
            return {"deleted": True, "document_id": public["id"]}

    def parse_stored_document(self, document_id: str, principal: dict[str, Any]) -> dict[str, Any]:
        from farm_twin.data.ingestion.document_review import parse_document
        from farm_twin.db.models import DocumentUploadORM
        actor = str(principal["sub"])
        with self.session_factory() as session, session.begin():
            row = session.get(DocumentUploadORM, self._uuid(document_id))
            if row is None or row.owner_id != actor:
                raise APIServiceError(404, "document not found")
            review = parse_document(row.category, row.filename, row.content_type, row.content_bytes)
            row.metadata_json = {**(row.metadata_json or {}), "review": review}
            row.processing_status = "PARSED" if review["status"] == "REVIEW_REQUIRED" else review["status"]
            row.validation_status = "PENDING_REVIEW"
            AuditRepo(session).append(actor, "document.parse", "document", f"document_{row.id}", None,
                                      {"category": row.category, "candidate_count": len(review["candidates"]), "status": review["status"]})
            return {"document_id": f"document_{row.id}", **review}

    def confirm_stored_document(self, document_id: str, payload: dict[str, Any], principal: dict[str, Any]) -> dict[str, Any]:
        from farm_twin.db.models import DocumentUploadORM
        actor = str(principal["sub"])
        confirmations = payload.get("confirmations")
        if not isinstance(confirmations, list):
            raise APIServiceError(422, "confirmations must be a list of explicitly confirmed parsed fields")
        with self.session_factory() as session, session.begin():
            row = session.get(DocumentUploadORM, self._uuid(document_id))
            if row is None or row.owner_id != actor:
                raise APIServiceError(404, "document not found")
            review = (row.metadata_json or {}).get("review")
            expected = {candidate["field"] for candidate in (review or {}).get("candidates", [])}
            supplied: dict[str, dict[str, Any]] = {}
            for item in confirmations:
                if not isinstance(item, dict) or item.get("confirmed") is not True or item.get("field") not in expected:
                    raise APIServiceError(422, "every confirmation must explicitly accept a parsed field")
                supplied[str(item["field"])] = item
            if set(supplied) != expected:
                raise APIServiceError(422, "confirm each parsed field individually before completing review")
            row.metadata_json = {**(row.metadata_json or {}), "confirmed_fields": supplied}
            row.validation_status = "CONFIRMED_BY_USER"
            row.processing_status = "REVIEWED"
            AuditRepo(session).append(actor, "document.confirm", "document", f"document_{row.id}",
                                      {"validation_status": "PENDING_REVIEW"}, {"validation_status": row.validation_status,
                                      "field_names": sorted(expected)})
            return {"document_id": f"document_{row.id}", "validation_status": row.validation_status,
                    "confirmed_fields": supplied, "observations_created": 0,
                    "must_show": "Confirmed imports remain document values; they are not yet converted to scientific observations."}

    def _tenant(self) -> str:
        principal = self._principal.get()
        if not principal:
            raise APIServiceError(401, "authenticated principal is unavailable")
        return str(principal["sub"])

    @staticmethod
    def _public_property(row: Any) -> dict[str, Any]:
        from geoalchemy2.shape import to_shape

        point = to_shape(row.ref_point) if row.ref_point is not None else None
        return {"id": f"property_{row.id}", "name": row.name, "country_iso": row.country_iso,
                "region_code": row.region_code, "tz": row.tz,
                "reference_point": [point.x, point.y] if point is not None else None,
                "crs_local_epsg": row.local_epsg, "currency": row.currency,
                "land_unit_factors": row.land_unit_factors}

    @staticmethod
    def _public_plot(row: Any) -> dict[str, Any]:
        from geoalchemy2.shape import to_shape
        from shapely.geometry import mapping
        from farm_twin.gis.plot_geometry import pick_local_epsg

        geometry = to_shape(row.geom) if row.geom is not None else None
        return {"id": f"plot_{row.id}", "property_id": f"property_{row.property_id}", "name": row.name,
                "geometry": mapping(geometry) if geometry is not None else None,
                "geometry_crs": "EPSG:4326" if geometry is not None else None,
                "area_m2": row.area_m2,
                "area_crs_epsg": pick_local_epsg(geometry.centroid.x, geometry.centroid.y) if geometry is not None else None,
                "eligible_uses": row.eligible_uses, "land_use_current": row.land_use,
                "metadata": row.metadata_json}

    def dispatch(
        self,
        operation: str,
        *,
        path: dict[str, str],
        query: dict[str, str],
        payload: dict[str, Any] | None,
        idempotency_key: str | None,
    ) -> Any:
        """Handle synchronous, data-backed operations. Long scientific work is queued, never faked."""
        actor = self._tenant()
        body = payload or {}
        try:
            with self.session_factory() as session, session.begin():
                if idempotency_key and operation not in {"job_status", "research_status", "research_execution_status", "recommendation_get", "models_list",
                                                         "properties_list", "plots_list", "observations_list"}:
                    request_hash = self._hash_request(operation, path, query, body)
                    cached = session.get(ApiIdempotencyORM, (actor, idempotency_key))
                    if cached is not None:
                        if cached.operation != operation or cached.request_hash != request_hash:
                            raise APIServiceError(409, "Idempotency-Key was reused for a different request")
                        return cached.response
                result = self._dispatch_tx(session, operation, path, query, body, idempotency_key, actor)
                if idempotency_key and operation not in {"job_status", "research_status", "research_execution_status", "recommendation_get", "models_list",
                                                         "properties_list", "plots_list", "observations_list"}:
                    session.add(ApiIdempotencyORM(tenant_id=actor, key=idempotency_key, operation=operation,
                                                  request_hash=self._hash_request(operation, path, query, body),
                                                  response=self._jsonable(result)))
                return result
        except APIServiceError:
            raise
        except (ValueError, TypeError) as exc:
            raise APIServiceError(422, str(exc)) from exc

    def _dispatch_tx(
        self, session: Session, operation: str, path: dict[str, str], query: dict[str, str],
        body: dict[str, Any], idempotency_key: str | None, actor: str,
    ) -> Any:
        if operation in {"research_import", "research_snapshot"}:
            from farm_twin.db.research_models import ResearchDataset
            from farm_twin.research.api import DatasetImport, SnapshotRequest
            from farm_twin.research.persistence import ResearchRepository
            repo = ResearchRepository(session)
            if operation == "research_import":
                data = DatasetImport.model_validate(body)
                ident = repo.create_dataset(data.name, "import", owner=actor)
                repo.append(ident, data.events)
                return {"dataset_id": str(ident), "records": len(data.events)}
            request = SnapshotRequest.model_validate(body)
            dataset = session.get(ResearchDataset, self._uuid(request.dataset_id))
            if dataset is None or dataset.owner_id != actor:
                raise APIServiceError(404, "dataset not found")
            cutoff = datetime.fromisoformat(request.as_of)
            state = repo.snapshot(dataset.id, as_of=cutoff, farm_id=request.farm_id, split_id=request.split_id,
                                  transform_hash=request.transform_hash, consent_scope=request.consent_scope)
            return {"snapshot_id": state.content_hash, "records": len(state.events),
                    "manifest": state.model_dump(mode="json", exclude={"events"})}
        if operation in {"research_execution", "research_cancel", "research_resume", "research_execution_status"}:
            from farm_twin.db.research_models import ResearchDataset, ResearchExecution
            from farm_twin.research.api import ExecutionRequest
            from farm_twin.research.persistence import ResearchRepository
            repo = ResearchRepository(session)
            if operation == "research_execution":
                from farm_twin.research.contracts import digest
                execution_request = ExecutionRequest.model_validate(body)
                dataset = session.get(ResearchDataset, self._uuid(execution_request.dataset_id))
                if dataset is None or dataset.owner_id != actor:
                    raise APIServiceError(404, "dataset not found")
                protocol = digest({"study": execution_request.study, "version": 1,
                                   "total": execution_request.total, "seed": execution_request.seed,
                                   "mode": execution_request.mode})
                execution = repo.create_execution(dataset.id, protocol_hash=protocol,
                                                  seed=execution_request.seed, total=execution_request.total,
                                                  study=execution_request.study, mode=execution_request.mode)
                repo.transition(execution, "QUEUED")
                self._enqueue(session, actor, "research_chunks", {"execution_id": str(execution)}, idempotency_key)
                return {"execution_id": str(execution), "state": "QUEUED"}
            execution = self._uuid(path["execution_id"])
            run = session.get(ResearchExecution, execution)
            dataset = session.get(ResearchDataset, run.dataset_id) if run else None
            if not run or not dataset or dataset.owner_id != actor:
                raise APIServiceError(404, "execution not found")
            if operation == "research_execution_status":
                return {"execution_id": str(execution), "study": run.study, "state": run.state, "completed": run.completed,
                        "total": run.total, "checkpoint_hash": run.checkpoint_hash}
            if operation == "research_cancel":
                repo.transition(execution, "CANCELLED" if run.state == "QUEUED" else "CANCEL_REQUESTED")
            else:
                repo.transition(execution, "QUEUED")
                self._enqueue(session, actor, "research_chunks", {"execution_id": str(execution)}, idempotency_key)
            return {"execution_id": str(execution), "state": run.state}
        if operation == "research_submit":
            from farm_twin.research.contracts import digest
            from farm_twin.research.api import ResearchRequest
            from farm_twin.research.persistence import ResearchRepository
            research_request = ResearchRequest.model_validate(body)
            repo = ResearchRepository(session)
            dataset_id = repo.create_dataset("Synthetic study", research_request.study, owner=actor)
            protocol = digest({"version": 1, **research_request.model_dump(mode="json")})
            execution = repo.create_execution(dataset_id, protocol_hash=protocol, seed=research_request.seed,
                                              total=research_request.repetitions, study=research_request.study,
                                              mode=research_request.mode)
            repo.transition(execution, "QUEUED")
            job = self._enqueue(session, actor, "research_chunks", {"execution_id": str(execution)}, idempotency_key)
            return {**job, "execution_id": str(execution)}
        if operation == "research_status":
            operation = "job_status"
        if operation == "document_delete":
            from farm_twin.db.models import DocumentUploadORM
            document_row = session.get(DocumentUploadORM, self._uuid(path.get("document_id", "")))
            if document_row is None or document_row.owner_id != actor:
                raise APIServiceError(404, "document not found")
            public_id = f"document_{document_row.id}"
            AuditRepo(session).append(actor, "document.delete", "document", public_id,
                                      {"category": document_row.category, "content_sha256": document_row.content_sha256}, {"deleted": True})
            session.delete(document_row)
            return {"deleted": True, "document_id": public_id}
        if operation == "properties_list":
            principal = self._principal.get() or {}
            roles = set(principal.get("roles", []))
            stmt = select(PropertyORM).where(PropertyORM.deleted_at.is_(None)).order_by(PropertyORM.name)
            permitted = principal.get("property_ids", [])
            if "ADMIN" not in roles and "*" not in permitted:
                ids = [self._uuid(i) for i in permitted if i != "*"]
                from sqlalchemy import or_
                stmt = stmt.where(or_(PropertyORM.owner_id == actor, PropertyORM.id.in_(ids))) if ids else stmt.where(PropertyORM.owner_id == actor)
            return [self._public_property(row) for row in session.scalars(stmt)]
        if operation == "properties_create":
            property_item = Property.model_validate(body)
            lon, lat = property_item.reference_point
            if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                raise APIServiceError(422, "reference_point must be WGS84 longitude, latitude")
            property_item.crs_local_epsg = property_item.crs_local_epsg or pick_local_epsg(lon, lat)
            PropertyRepo(session).create(property_item, owner_id=actor)
            AuditRepo(session).append(actor, "property.create", "property", property_item.id, None,
                                      {"name": property_item.name, "country_iso": property_item.country_iso})
            return property_item.model_dump(mode="json")
        if operation in {"plots_list", "plots_create"}:
            property_id = path["property_id"]
            parent = session.get(PropertyORM, self._uuid(property_id))
            if parent is None or parent.deleted_at is not None:
                raise APIServiceError(404, "property not found")
            if operation == "plots_list":
                plot_rows = session.scalars(select(PlotORM).where(PlotORM.property_id == parent.id, PlotORM.deleted_at.is_(None)).order_by(PlotORM.name))
                return [self._public_plot(plot_row) for plot_row in plot_rows]
            from shapely.geometry import shape

            geometry_data = body.get("geometry")
            if isinstance(geometry_data, dict) and geometry_data.get("type") == "Feature":
                geometry_data = geometry_data.get("geometry")
            if not isinstance(geometry_data, dict):
                raise APIServiceError(422, "plot geometry must be GeoJSON Polygon")
            geometry = shape(geometry_data)
            siblings = []
            from geoalchemy2.shape import to_shape
            for row in session.scalars(select(PlotORM.geom).where(PlotORM.property_id == parent.id)):
                siblings.append(to_shape(row))
            issues = validate_plot(geometry, siblings)
            repaired = next((issue.get("repaired") for issue in issues
                             if issue.get("code") == "invalid_geometry_repaired"), None)
            if repaired is not None:
                geometry = repaired
                if geometry.geom_type != "Polygon":
                    raise APIServiceError(422, "self-intersection repair did not produce one Polygon")
                issues = validate_plot(geometry, siblings)
            fatal = [issue for issue in issues if issue.get("severity") == "ERROR"]
            if fatal:
                raise APIServiceError(422, f"plot geometry rejected: {fatal}")
            allowed = {LandUse(value) for value in body.get("eligible_uses", ["CROPLAND", "FALLOW"])}
            plot_item = Plot(id=body.get("id") or f"plot_{uuid4()}", property_id=f"property_{parent.id}",
                        name=str(body["name"]), geometry=geometry, area_m2=area_m2(geometry),
                        eligible_uses=allowed,
                        land_use_current=LandUse(body.get("land_use_current", "CROPLAND")))
            PlotRepo(session).create(plot_item)
            plot_row = session.get(PlotORM, self._uuid(plot_item.id))
            if plot_row is None:
                raise APIServiceError(500, "plot persistence failed")
            if isinstance(body.get("metadata"), dict):
                plot_row.metadata_json = body["metadata"]
            AuditRepo(session).append(actor, "plot.create", "plot", plot_item.id, None,
                                      {"name": plot_item.name, "area_m2": plot_item.area_m2})
            return self._public_plot(plot_row)
        if operation == "plot_update":
            plot_id = self._uuid(path["plot_id"])
            plot_row = session.get(PlotORM, plot_id)
            if plot_row is None or plot_row.deleted_at is not None or plot_row.geom is None:
                raise APIServiceError(404, "plot not found")
            from shapely.geometry import shape
            from geoalchemy2.shape import from_shape, to_shape

            old = self._public_plot(plot_row)
            geometry_data = body.get("geometry")
            if isinstance(geometry_data, dict) and geometry_data.get("type") == "Feature":
                geometry_data = geometry_data.get("geometry")
            if not isinstance(geometry_data, dict) or geometry_data.get("type") != "Polygon":
                raise APIServiceError(422, "plot geometry must be GeoJSON Polygon")
            geometry = shape(geometry_data)
            siblings = [to_shape(other.geom) for other in session.scalars(select(PlotORM).where(
                PlotORM.property_id == plot_row.property_id, PlotORM.id != plot_row.id,
                PlotORM.deleted_at.is_(None), PlotORM.geom.is_not(None)
            )) if other.geom is not None]
            issues = validate_plot(geometry, siblings)
            fatal = [issue for issue in issues if issue.get("severity") == "ERROR"]
            if fatal:
                raise APIServiceError(422, f"plot geometry rejected: {fatal}")
            plot_row.name = str(body.get("name", plot_row.name))
            plot_row.geom = from_shape(geometry, srid=4326)
            plot_row.area_m2 = area_m2(geometry)
            if "eligible_uses" in body:
                plot_row.eligible_uses = [LandUse(value).value for value in body["eligible_uses"]]
            if "land_use_current" in body:
                plot_row.land_use = LandUse(body["land_use_current"]).value
            if "metadata" in body:
                if not isinstance(body["metadata"], dict):
                    raise APIServiceError(422, "plot metadata must be an object")
                plot_row.metadata_json = {**(plot_row.metadata_json or {}), **body["metadata"]}
            session.flush()
            updated = self._public_plot(plot_row)
            AuditRepo(session).append(actor, "plot.update", "plot", path["plot_id"], old,
                                      {"name": updated["name"], "area_m2": updated["area_m2"]})
            return updated
        if operation == "plot_delete":
            from farm_twin.db.models import DocumentUploadORM
            deleted_plot = session.get(PlotORM, self._uuid(path["plot_id"]))
            if deleted_plot is None or deleted_plot.deleted_at is not None:
                raise APIServiceError(404, "plot not found")
            parent = session.get(PropertyORM, deleted_plot.property_id) if deleted_plot.property_id else None
            if parent is None or parent.owner_id != actor and "ADMIN" not in set((self._principal.get() or {}).get("roles", [])):
                raise APIServiceError(404, "plot not found")
            plot_id = deleted_plot.id
            documents = list(session.scalars(select(DocumentUploadORM).where(DocumentUploadORM.plot_id == plot_id)))
            for document in documents:
                AuditRepo(session).append(actor, "document.delete", "document", f"document_{document.id}",
                    {"category": document.category, "content_sha256": document.content_sha256}, {"deleted": True, "reason": "plot_deleted"})
                session.delete(document)
            AuditRepo(session).append(actor, "plot.delete", "plot", path["plot_id"],
                {"name": deleted_plot.name, "area_m2": deleted_plot.area_m2}, {"deleted": True, "spatial_tombstone": True})
            deleted_plot.name, deleted_plot.geom, deleted_plot.area_m2 = "Deleted plot", None, None
            deleted_plot.elevation_m = deleted_plot.slope_deg = deleted_plot.aspect_deg = None
            deleted_plot.metadata_json, deleted_plot.deleted_at = {}, datetime.now(timezone.utc)
            return {"deleted": True, "plot_id": path["plot_id"], "observations_retained": True}
        if operation == "plot_state":
            plot_id = self._uuid(path["plot_id"])
            state_plot = session.get(PlotORM, plot_id)
            if state_plot is None or state_plot.deleted_at is not None:
                raise APIServiceError(404, "plot not found")
            as_of = date.fromisoformat(query["date"]) if query.get("date") else date.today()
            observations = session.scalars(
                select(ObservationORM).where(
                    ObservationORM.plot_id == plot_id,
                    ObservationORM.observed_at <= datetime.combine(as_of, datetime.max.time(), tzinfo=timezone.utc),
                    ObservationORM.superseded_by.is_(None),
                ).order_by(ObservationORM.observed_at)
            )
            return {"plot": self._public_plot(state_plot), "as_of": as_of.isoformat(),
                    "observations": [self._public_observation(row) for row in observations],
                    "state": None, "state_provenance": "MISSING"}
        if operation in {"observations_list", "observations_create"}:
            plot_id = self._uuid(path["plot_id"])
            observed_plot = session.get(PlotORM, plot_id)
            if observed_plot is None or observed_plot.deleted_at is not None:
                raise APIServiceError(404, "plot not found")
            if operation == "observations_list":
                rows = session.scalars(select(ObservationORM).where(
                    ObservationORM.plot_id == plot_id, ObservationORM.superseded_by.is_(None)
                ).order_by(ObservationORM.observed_at))
                return [self._public_observation(row) for row in rows]
            source = body.get("source")
            if source not in {ValueSource.MEASURED.value, ValueSource.IMPORTED.value}:
                raise APIServiceError(422, "observations must be MEASURED or IMPORTED")
            observed_at = datetime.fromisoformat(str(body["observed_at"]).replace("Z", "+00:00"))
            if observed_at.tzinfo is None:
                raise APIServiceError(422, "observed_at must include a timezone")
            variable = str(body["variable"])
            if session.get(VariableDefORM, variable) is None:
                raise APIServiceError(422, f"variable {variable!r} is not registered; register its canonical unit first")
            observation_row = {"id": uuid4(), "plot_id": plot_id, "property_id": observed_plot.property_id, "variable": variable,
                   "depth_top_m": body.get("depth_top_m"), "depth_bottom_m": body.get("depth_bottom_m"),
                   "observed_at": observed_at, "value": float(body["value"]), "unit": str(body["unit"]),
                   "source": source, "method": body.get("method"),
                   "dataset_id": self._uuid(body["dataset_id"]) if body.get("dataset_id") else None,
                   "uncertainty_sd": body.get("uncertainty_sd"), "quality_flags": body.get("quality_flags", [])}
            inserted = ObservationRepo(session, ObservationORM).insert_many([observation_row])
            if not inserted:
                duplicate = session.scalar(select(ObservationORM).where(
                    ObservationORM.plot_id == plot_id, ObservationORM.variable == variable,
                    ObservationORM.observed_at == observed_at, ObservationORM.dataset_id == observation_row["dataset_id"]
                ))
                if duplicate:
                    return self._public_observation(duplicate)
                raise APIServiceError(409, "observation conflicts with an existing unique key")
            AuditRepo(session).append(actor, "observation.create", "plot", path["plot_id"], None,
                                      {"variable": variable, "source": source})
            return {"id": str(observation_row["id"]), "variable": variable, "value": observation_row["value"], "unit": observation_row["unit"],
                    "source": source, "observed_at": observed_at.isoformat()}
        if (operation.startswith("scenarios_") and operation != "scenarios_compare") or operation.startswith("scenario_"):
            return self._scenario(session, operation, path, body, actor, idempotency_key)
        if operation == "job_status":
            from farm_twin.db.models import AsyncJobORM
            job_row = session.get(AsyncJobORM, self._uuid(path["job_id"]))
            if job_row is None or (job_row.tenant_id != actor and "ADMIN" not in self._roles()):
                raise APIServiceError(404, "job not found")
            return {"job_id": str(job_row.id), "status": job_row.status, "attempts": job_row.attempts,
                    "result": job_row.result, "error": job_row.error}
        if operation == "recommendation_get":
            recommendation = RecommendationRepo(session).get_public(path["recommendation_id"])
            if recommendation is None:
                raise APIServiceError(404, "recommendation not found")
            return recommendation
        if operation in {"recommendation_approve", "recommendation_reject", "recommendation_modify"}:
            decision = {"recommendation_approve": "APPROVED", "recommendation_reject": "REJECTED",
                        "recommendation_modify": "MODIFIED"}[operation]
            recommendation_id = path["recommendation_id"]
            recommendation_row = session.get(RecommendationORM, self._uuid(recommendation_id))
            if recommendation_row is None:
                raise APIServiceError(404, "recommendation not found")
            approval_id = ApprovalRepo(session).record(
                recommendation_id, decided_by=actor, decision=decision,
                note=str(body.get("note", "")), token_hash=None,
            )
            previous_status = recommendation_row.status
            recommendation_row.status = decision
            AuditRepo(session).append(actor, f"recommendation.{decision.lower()}", "recommendation",
                                      recommendation_id, {"status": previous_status},
                                      {"status": decision, "approval_id": approval_id})
            return {"approval_id": approval_id, "recommendation_id": recommendation_id, "decision": decision}
        if operation == "outcome_create":
            if body.get("source") not in {ValueSource.MEASURED.value, ValueSource.IMPORTED.value}:
                raise APIServiceError(422, "outcomes must be MEASURED or IMPORTED records")
            observed_at = datetime.fromisoformat(str(body["observed_at"]).replace("Z", "+00:00"))
            if observed_at.tzinfo is None:
                raise APIServiceError(422, "observed_at must include a timezone")
            identifier = OutcomeRepo(session).record(
                variable=str(body["variable"]), observed_at=observed_at, value=float(body["value"]),
                unit=str(body["unit"]), intervention_id=body.get("intervention_id"),
                prediction_id=body.get("prediction_id"), predicted_mean=body.get("predicted_mean"),
            )
            return {"id": identifier, "source": body["source"], "observed_at": observed_at.isoformat()}
        if operation in {"calibration_status", "calibration_history"}:
            calibration_rows = list(session.scalars(select(CalibrationRunORM).order_by(CalibrationRunORM.created_at.desc()).limit(100)))
            history = [{"id": str(calibration.id), "model": calibration.model, "decision": calibration.decision,
                        "reason": calibration.reason, "created_at": calibration.created_at.isoformat() if calibration.created_at else None}
                       for calibration in calibration_rows]
            return {"status": "no_calibration_runs" if not calibration_rows else "history_available",
                    "history": history} if operation == "calibration_status" else history
        if operation == "models_list":
            if self.model_registry is None:
                return []
            return [info.model_dump(mode="json") for _, info in self.model_registry._models.values()]
        if operation in {"weather_data", "weather_forecast"}:
            provider = self.providers.get("weather")
            if provider is None:
                raise APIServiceError(503, "weather provider is not configured; no data were fabricated")
            return self._provider_weather(provider, operation, query)
        if operation == "quality_report":
            return self._quality(session, path["plot_id"])
        if operation == "scenarios_compare":
            ids = body.get("scenario_ids", [])
            rows = session.scalars(select(ScenarioORM).where(ScenarioORM.id.in_([self._uuid(i) for i in ids])))
            return {"scenario_ids": [str(row.id) for row in rows], "paired": True,
                    "status": "requires_simulation_results", "property_kpis": {}}
        handler = self.job_handlers.get(operation)
        if handler is not None:
            result = handler(session=session, path=path, query=query, payload=body, actor=actor,
                             idempotency_key=idempotency_key)
            if hasattr(result, "__await__"):
                raise APIServiceError(500, "async operation adapters must be invoked through the worker")
            return self._jsonable(result)
        raise APIServiceError(503, f"operation {operation!r} requires a configured service adapter")

    def _scenario(self, session: Session, operation: str, path: dict[str, str], body: dict[str, Any],
                  actor: str, idempotency_key: str | None) -> Any:
        property_id = body.get("property_id")
        identifier = path.get("scenario_id")
        row = session.get(ScenarioORM, self._uuid(identifier)) if identifier else None
        if operation in {"scenarios_list", "scenarios_create"} and operation == "scenarios_list":
            stmt = select(ScenarioORM).where(ScenarioORM.owner_id == actor).order_by(ScenarioORM.created_at.desc())
            return [self._public_scenario(item) for item in session.scalars(stmt)]
        if operation == "scenarios_create":
            if not property_id or session.get(PropertyORM, self._uuid(property_id)) is None:
                raise APIServiceError(422, "scenario requires an existing property_id")
            config = dict(body)
            config["id"] = config.get("id") or f"scenario_{uuid4()}"
            config.setdefault("seed", 0)
            config.setdefault("plan", {"interventions": []})
            config.setdefault("weather", {"kind": "HISTORICAL_REPLAY", "n": 1})
            scenario = Scenario.model_validate(config)
            data = scenario.model_dump(mode="json")
            orm = ScenarioORM(id=self._uuid(scenario.id), property_id=self._uuid(property_id), owner_id=actor,
                              name=scenario.name, config=data)
            session.add(orm)
            session.flush()
            return self._public_scenario(orm)
        if row is None or (row.owner_id != actor and "ADMIN" not in self._roles()):
            raise APIServiceError(404, "scenario not found")
        if operation == "scenario_get":
            return self._public_scenario(row)
        if operation == "scenario_update":
            merged = {**row.config, **body}
            updated = Scenario.model_validate(merged).model_dump(mode="json")
            row.config, row.name, row.updated_at = updated, updated["name"], datetime.now(timezone.utc)
            return self._public_scenario(row)
        if operation == "scenario_delete":
            session.delete(row)
            return {"deleted": True, "scenario_id": identifier}
        if operation == "scenario_run":
            return self._enqueue(session, actor, "scenario_run", {"scenario_id": identifier}, idempotency_key)
        raise APIServiceError(422, f"scenario operation {operation!r} is invalid")

    @staticmethod
    def _public_scenario(row: Any) -> dict[str, Any]:
        return {"id": f"scenario_{row.id}", "property_id": f"property_{row.property_id}",
                "name": row.name, **row.config, "created_at": row.created_at.isoformat(),
                "updated_at": row.updated_at.isoformat()}

    def submit_simulation(self, payload: dict[str, Any], idempotency_key: str) -> dict[str, Any]:
        actor = self._tenant()
        with self.session_factory() as session, session.begin():
            return self._enqueue(session, actor, "simulate_season", payload, idempotency_key)

    def _enqueue(self, session: Session, tenant: str, kind: str, payload: dict[str, Any], key: str | None) -> dict[str, Any]:
        if not key:
            raise APIServiceError(400, "Idempotency-Key is required for queued work")
        return PostgresJobQueue(session).enqueue(tenant, kind, payload, key)

    @staticmethod
    def _uuid(value: str) -> UUID:
        try:
            return UUID(value.rsplit("_", 1)[-1])
        except (ValueError, AttributeError) as exc:
            raise APIServiceError(422, "identifier must be a UUID or typed UUID") from exc

    def _roles(self) -> set[str]:
        principal = self._principal.get() or {}
        return set(principal.get("roles", []))

    @staticmethod
    def _public_observation(row: Any) -> dict[str, Any]:
        return {"id": str(row.id), "plot_id": f"plot_{row.plot_id}" if row.plot_id else None,
                "variable": row.variable, "observed_at": row.observed_at.isoformat(), "value": row.value,
                "unit": row.unit, "source": row.source, "method": row.method,
                "uncertainty_sd": row.uncertainty_sd, "quality_flags": row.quality_flags}

    @staticmethod
    def _provider_weather(provider: Any, operation: str, query: dict[str, str]) -> Any:
        if operation == "weather_data":
            frame = provider.fetch_daily(float(query["lon"]), float(query["lat"]),
                                         date.fromisoformat(query["start"]), date.fromisoformat(query["end"]))
            return frame.model_dump(mode="json") if hasattr(frame, "model_dump") else frame
        forecast = getattr(provider, "fetch_forecast", None)
        if forecast is None:
            raise APIServiceError(503, "configured weather provider does not provide forecasts")
        frame = forecast(float(query["lon"]), float(query["lat"]), int(query.get("days", 14)))
        return frame.model_dump(mode="json") if hasattr(frame, "model_dump") else frame

    def _quality(self, session: Session, plot_id: str) -> dict[str, Any]:
        plot = session.get(PlotORM, self._uuid(plot_id))
        if plot is None:
            raise APIServiceError(404, "plot not found")
        observations = list(session.scalars(select(ObservationORM).where(ObservationORM.plot_id == plot.id,
                                                                           ObservationORM.superseded_by.is_(None))))
        observed = {row.variable for row in observations}
        # Variable registration describes data shape, not the requirements of
        # a selected model; do not infer a completeness score from the registry.
        return {"plot_id": plot_id, "observations_count": len(observations), "variables": sorted(observed),
                "completeness": None, "completeness_status": "UNSCORABLE_NO_MODEL_REQUIREMENTS",
                "issues": [], "validation_status": "NOT_SCIENTIFICALLY_VALIDATED"}

    @staticmethod
    def _hash_request(operation: str, path: dict[str, Any], query: dict[str, Any], body: dict[str, Any]) -> str:
        encoded = json.dumps({"operation": operation, "path": path, "query": query, "payload": body},
                             sort_keys=True, separators=(",", ":"), default=str)
        from hashlib import sha256
        return sha256(encoded.encode()).hexdigest()

    @classmethod
    def _jsonable(cls, value: Any) -> Any:
        if hasattr(value, "model_dump"):
            return cls._jsonable(value.model_dump(mode="json"))
        if isinstance(value, dict):
            return {str(k): cls._jsonable(v) for k, v in value.items()}
        if isinstance(value, (tuple, list, set)):
            return [cls._jsonable(item) for item in value]
        if hasattr(value, "isoformat"):
            return value.isoformat()
        return value
