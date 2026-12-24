"""
FILE: farm_twin/api/routers.py
PURPOSE: FastAPI service exposing the core to the UI and agents. Versioned under /api/v1; OpenAPI auto-generated; pydantic models from domain; auth via OIDC/JWT (RBAC from agents/governance).
ROUTES (all return provenance-bearing models):
  /properties, /properties/{id}/plots (CRUD; geometry GeoJSON in/out), /plots/{id}/state?date= (FarmState view), /plots/{id}/observations (POST idempotent, GET series),
  /uploads/soil-report (multipart -> ingestion pipeline -> IngestionResult needing confirmation), /uploads/{id}/confirm,
  /data/weather?lon&lat&start&end, /data/forecast, /quality/{plot_id} (issues + completeness),
  /simulate/season (POST: plot, crop, plan, n_weather) -> sim_run id (async job; GET /jobs/{id}), /scenarios (CRUD), /scenarios/{id}/run, /scenarios/compare,
  /optimize (POST) -> job -> Pareto frontier ; /voi/rank ; /recommendations/{id} ; /recommendations/{id}/approve|reject|modify (human only),
  /outcomes (POST) ; /calibration/status|history ; /models (registry, versions, validation status) ; /agent/chat (SSE stream of agent events + approval interrupts) ; /agent/threads/{id}/resume.
  Long jobs run in a worker queue (Celery/RQ or arq) with progress events; results stored in DB; idempotency keys on POST.
  Rate limits, request size limits (uploads 25 MB), content-type sniffing, virus scan hook for uploads, CORS allowlist, structured logging with request ids.
TESTS: contract tests from OpenAPI; auth/RBAC; idempotency; upload size limit.
"""

from typing import Any
from uuid import uuid4
import json
import logging
import os
import re
from datetime import datetime, timezone

MAX_UPLOAD_BYTES = 25 * 1024 * 1024


def create_app(service: Any = None) -> Any:
    """Create the API boundary; authentication, queue, and persistence adapters are injected."""
    try:
        import asyncio
        import inspect

        from fastapi import FastAPI, HTTPException, UploadFile, File, Header, Request, Form
        from fastapi.responses import JSONResponse
        from fastapi.middleware.cors import CORSMiddleware
    except ImportError as exc:
        raise RuntimeError("FastAPI and python-multipart must be installed to run the API") from exc
    app = FastAPI(title="Farm Digital Twin API", version="1.0.0", openapi_url="/api/v1/openapi.json")
    origins = [item.strip() for item in os.environ.get("FARM_TWIN_CORS_ORIGINS", "").split(",") if item.strip()]
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
        )
    logger = logging.getLogger("farm_twin.api")
    rate_window_s = 60.0
    max_requests = max(
        1,
        int(os.environ.get("RATE_LIMIT_PER_MIN", os.environ.get("FARM_TWIN_RATE_LIMIT_PER_MIN", "120"))),
    )

    async def dispatch(request: Any, operation: str, payload: dict[str, Any] | None = None) -> Any:
        if service is None or not hasattr(service, "dispatch"):
            raise HTTPException(503, "application service is not configured")
        await authorize(request, operation, {**request.path_params, **(payload or {})})
        arguments = {
            "path": request.path_params,
            "query": dict(request.query_params),
            "payload": payload,
            "idempotency_key": request.headers.get("Idempotency-Key"),
        }
        try:
            method = service.dispatch
            if inspect.iscoroutinefunction(method):
                result = await method(operation, **arguments)
            else:
                result = await asyncio.to_thread(method, operation, **arguments)
            return await result if inspect.isawaitable(result) else result
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code is not None:
                raise HTTPException(int(status_code), str(exc)) from exc
            raise

    async def authorize(request: Any, operation: str, resource: dict[str, Any]) -> Any:
        if service is None or not hasattr(service, "authorize"):
            raise HTTPException(503, "RBAC authorization adapter is not configured")
        decision = service.authorize(getattr(request.state, "principal", None), operation, resource)
        if inspect.isawaitable(decision):
            decision = await decision
        if not decision:
            raise HTTPException(403, "not authorized for this operation")

    @app.middleware("http")
    async def authenticate(request: Any, call_next: Any) -> Any:
        content_length = request.headers.get("content-length")
        if content_length and content_length.isdigit() and int(content_length) > MAX_UPLOAD_BYTES:
            return JSONResponse(status_code=413, content={"detail": "request exceeds 25 MB"})
        public_health_path = request.url.path in {"/health", "/ready", "/api/v1/health"}
        client_key = request.client.host if request.client else "unknown"
        if request.method != "OPTIONS" and not public_health_path and service is not None:
            limiter = getattr(service, "consume_rate_limit", None)
            if limiter is None:
                return JSONResponse(status_code=503, content={"detail": "shared rate limiter is not configured"})
            allowed = await asyncio.to_thread(limiter, client_key, now=datetime.now(timezone.utc),
                                              window_seconds=int(rate_window_s), maximum=max_requests)
            if not allowed:
                return JSONResponse(status_code=429, content={"detail": "request rate limit exceeded"})
        request_id = request.headers.get("X-Request-ID", "")
        if not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", request_id):
            request_id = str(uuid4())
        if request.method == "OPTIONS" or public_health_path or request.url.path == "/api/v1/auth/demo-login" or request.url.path.endswith("/openapi.json"):
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            return response
        if service is None or not hasattr(service, "authenticate"):
            response = JSONResponse(status_code=503, content={"detail": "OIDC/JWT authentication adapter is not configured"})
            response.headers["X-Request-ID"] = request_id
            return response
        authorization = request.headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            response = JSONResponse(status_code=401, content={"detail": "Bearer token required"})
            response.headers["X-Request-ID"] = request_id
            return response
        principal = service.authenticate(authorization[7:])
        if inspect.isawaitable(principal):
            principal = await principal
        if principal is None:
            response = JSONResponse(status_code=401, content={"detail": "invalid or expired token"})
            response.headers["X-Request-ID"] = request_id
            return response
        request.state.principal = principal
        request.state.request_id = request_id
        try:
            response = await call_next(request)
        except Exception:
            logger.exception("request failed", extra={"request_id": request_id})
            raise
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/api/v1/health")
    async def health() -> Any:
        return {"status": "ok", "service": "farm-twin"}

    @app.get("/health", include_in_schema=False)
    async def root_health() -> Any:
        return {"status": "ok", "service": "farm-twin"}

    @app.get("/ready", include_in_schema=False)
    async def ready() -> Any:
        from sqlalchemy import create_engine, text
        from dotenv import dotenv_values
        from farm_twin.core.config import Settings
        from farm_twin.models.crop.selection import resolve_crop_engine_id

        settings = Settings()
        engine = create_engine(settings.db.url, connect_args={"connect_timeout": 2})
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT PostGIS_Version()"))
                migration = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
        except Exception as exc:
            raise HTTPException(503, "database is unavailable or migrations have not run") from exc
        finally:
            engine.dispose()
        local_env = dotenv_values(".env")
        def configured(name: str) -> bool:
            return bool((os.environ.get(name) or local_env.get(name) or "").strip())

        imd_path = os.environ.get("IMD_DATA_DIR") or local_env.get("IMD_DATA_DIR", "./data/imd")
        imd_ready = bool(imd_path) and os.path.isdir(imd_path or '') and any(
            entry.is_file() and entry.name.lower() != "readme.md" for entry in os.scandir(imd_path)
        )
        providers = {
            "OPEN_METEO": "configured" if configured("OPEN_METEO_BASE_URL") else "not_configured",
            "NASA_POWER": "configured" if configured("NASA_POWER_BASE_URL") else "not_configured",
            "SOILGRIDS": "configured" if configured("SOILGRIDS_BASE_URL") else "not_configured",
            "AGMARKNET": "configured" if configured("AGMARKNET_API_KEY") and configured("AGMARKNET_RESOURCE_ID") else "not_configured",
            "IMD": "configured" if imd_ready else "not_configured",
        }
        crop_engine_id = resolve_crop_engine_id()
        return {
            "status": "ready" if service is not None else "degraded",
            "database": "ok",
            "migration": migration,
            "providers": providers,
            "engine": {
                "id": crop_engine_id,
                "must_show": (
                    "native engine not reference-matched"
                    if crop_engine_id == "aquacrop_native"
                    else "AquaCrop-OSPy reference fixture matched; not field-validated"
                ),
            },
            "model_status": {"farm_twin": "coded; validation incomplete"},
            "application_service": service is not None,
        }

    @app.post("/api/v1/auth/demo-login", include_in_schema=False)
    async def demo_login(payload: dict[str, Any]) -> Any:
        if service is None or not hasattr(service, "login_demo"):
            raise HTTPException(503, "demo authentication is not configured")
        identity = await asyncio.to_thread(service.login_demo, str(payload.get("username", "")), str(payload.get("password", "")))
        if identity is None:
            raise HTTPException(401, "invalid demo credentials")
        return identity

    async def forwarded(request: Request) -> Any:
        payload = None
        if request.method in {"POST", "PUT", "PATCH"}:
            try:
                payload = await request.json()
            except Exception:
                payload = None
        operation = request.scope["route"].name
        return await dispatch(request, operation, payload)

    routes = [
        ("/api/v1/research/datasets", "research_import", ["POST"]),
        ("/api/v1/research/snapshots", "research_snapshot", ["POST"]),
        ("/api/v1/research/executions", "research_execution", ["POST"]),
        ("/api/v1/research/executions/{execution_id}/cancel", "research_cancel", ["POST"]),
        ("/api/v1/research/executions/{execution_id}/resume", "research_resume", ["POST"]),
        ("/api/v1/research/executions/{execution_id}", "research_execution_status", ["GET"]),
        ("/api/v1/research/runs", "research_submit", ["POST"]),
        ("/api/v1/research/runs/{job_id}", "research_status", ["GET"]),
        ("/api/v1/properties", "properties_list", ["GET"]),
        ("/api/v1/properties", "properties_create", ["POST"]),
        ("/api/v1/properties/{property_id}/plots", "plots_list", ["GET"]),
        ("/api/v1/properties/{property_id}/plots", "plots_create", ["POST"]),
        ("/api/v1/plots/{plot_id}", "plot_update", ["PUT"]),
        ("/api/v1/plots/{plot_id}", "plot_delete", ["DELETE"]),
        ("/api/v1/plots/{plot_id}/state", "plot_state", ["GET"]),
        ("/api/v1/plots/{plot_id}/observations", "observations_list", ["GET"]),
        ("/api/v1/plots/{plot_id}/observations", "observations_create", ["POST"]),
        ("/api/v1/uploads/{upload_id}/confirm", "soil_report_confirm", ["POST"]),
        ("/api/v1/data/weather", "weather_data", ["GET"]),
        ("/api/v1/data/forecast", "weather_forecast", ["GET"]),
        ("/api/v1/quality/{plot_id}", "quality_report", ["GET"]),
        ("/api/v1/jobs/{job_id}", "job_status", ["GET"]),
        ("/api/v1/scenarios", "scenarios_list", ["GET"]),
        ("/api/v1/scenarios", "scenarios_create", ["POST"]),
        ("/api/v1/scenarios/{scenario_id}", "scenario_get", ["GET"]),
        ("/api/v1/scenarios/{scenario_id}", "scenario_update", ["PATCH"]),
        ("/api/v1/scenarios/{scenario_id}", "scenario_delete", ["DELETE"]),
        ("/api/v1/scenarios/{scenario_id}/run", "scenario_run", ["POST"]),
        ("/api/v1/scenarios/compare", "scenarios_compare", ["POST"]),
        ("/api/v1/optimize", "optimize", ["POST"]),
        ("/api/v1/voi/rank", "voi_rank", ["POST"]),
        ("/api/v1/recommendations/{recommendation_id}", "recommendation_get", ["GET"]),
        ("/api/v1/recommendations/{recommendation_id}/approve", "recommendation_approve", ["POST"]),
        ("/api/v1/recommendations/{recommendation_id}/reject", "recommendation_reject", ["POST"]),
        ("/api/v1/recommendations/{recommendation_id}/modify", "recommendation_modify", ["POST"]),
        ("/api/v1/outcomes", "outcome_create", ["POST"]),
        ("/api/v1/calibration/status", "calibration_status", ["GET"]),
        ("/api/v1/calibration/history", "calibration_history", ["GET"]),
        ("/api/v1/models", "models_list", ["GET"]),
        ("/api/v1/reports/build", "report_build", ["POST"]),
        ("/api/v1/agent/threads/{thread_id}/resume", "agent_resume", ["POST"]),
        ("/api/v1/plots/{plot_id}/zones", "zones_get", ["GET"]),
        ("/api/v1/plots/{plot_id}/zones", "zones_replace", ["PUT"]),
        ("/api/v1/evaluate", "evaluate", ["POST"]),
        ("/api/v1/spacing/plan", "spacing_plan", ["POST"]),
        ("/api/v1/hydraulics/design", "hydraulics_design", ["POST"]),
        ("/api/v1/shading/evaluate", "shading_evaluate", ["POST"]),
        ("/api/v1/emulator/what-if", "emulator_what_if", ["POST"]),
        ("/api/v1/farmer/profile", "farmer_profile_get", ["GET"]),
        ("/api/v1/farmer/profile", "farmer_profile_update", ["PUT"]),
        ("/api/v1/farmer/preferences", "farmer_preferences_get", ["GET"]),
        ("/api/v1/farmer/preferences", "farmer_preferences_update", ["PUT"]),
    ]
    for path, operation, methods in routes:
        app.add_api_route(
            path, forwarded, methods=methods, name=operation,
            responses={200: {"description": "JSON service response", "content": {"application/json": {
                "schema": {"oneOf": [{"type": "object", "additionalProperties": True},
                                     {"type": "array", "items": {}}, {"type": "string"},
                                     {"type": "number"}, {"type": "boolean"}, {"type": "null"}]}
            }}}},
        )

    @app.post("/api/v1/coach/today")
    async def coach_today(request: Request, payload: dict[str, Any]) -> Any:
        await authorize(request, "coach_today", {})
        if service is None or not hasattr(service, "coach_today"):
            raise HTTPException(503, "coach Today service is not configured")
        result = service.coach_today(payload, request.state.principal)
        if inspect.isawaitable(result):
            result = await result
        return result.model_dump(mode="json") if hasattr(result, "model_dump") else result

    @app.post("/api/v1/agent/chat")
    async def agent_chat(request: Request, payload: dict[str, Any]) -> Any:
        from fastapi.responses import StreamingResponse

        await authorize(request, "agent_chat", {})
        if service is None or not hasattr(service, "stream_agent"):
            raise HTTPException(503, "agent stream service is not configured")
        events = service.stream_agent(payload, request.state.principal)
        if hasattr(events, "__await__"):
            events = await events

        async def event_stream() -> Any:
            async for event in events:
                event_type = str(event.get("type", "message")) if isinstance(event, dict) else "message"
                yield f"event: {event_type}\ndata: {json.dumps(event, default=str)}\n\n"

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    @app.post("/api/v1/simulate/season", status_code=202)
    async def simulate(
        request: Request,
        payload: dict[str, Any],
        idempotency_key: str | None = Header(default=None),
    ) -> Any:
        if service is None or not hasattr(service, "submit_simulation"):
            raise HTTPException(503, "simulation service unavailable")
        if not idempotency_key:
            raise HTTPException(400, "Idempotency-Key is required")
        await authorize(request, "simulate", {})
        try:
            submit = service.submit_simulation
            result = await submit(payload, idempotency_key) if inspect.iscoroutinefunction(submit) else await asyncio.to_thread(
                submit, payload, idempotency_key
            )
            return await result if hasattr(result, "__await__") else result
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code is not None:
                raise HTTPException(int(status_code), str(exc)) from exc
            raise

    @app.post("/api/v1/uploads/soil-report", status_code=202)
    async def soil_upload(request: Request, file: UploadFile = File(...)) -> Any:
        if file.content_type not in {"application/pdf", "text/csv", "text/plain"}:
            raise HTTPException(415, "unsupported content type")
        data = await file.read(MAX_UPLOAD_BYTES + 1)
        if len(data) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "upload exceeds 25 MB")
        if file.content_type == "application/pdf" and not data.startswith(b"%PDF-"):
            raise HTTPException(415, "file content does not match PDF declaration")
        if file.content_type in {"text/csv", "text/plain"}:
            try:
                data.decode("utf-8-sig")
            except UnicodeDecodeError as exc:
                raise HTTPException(415, "text upload must be valid UTF-8") from exc
        scanner = getattr(service, "scan_upload", None)
        if scanner is None:
            raise HTTPException(503, "malware scanning is not configured")
        if scanner is not None:
            clean = scanner(data, file.filename, file.content_type)
            if hasattr(clean, "__await__"):
                clean = await clean
            if not clean:
                raise HTTPException(422, "upload rejected by malware scanning hook")
        if service is None or not hasattr(service, "ingest_soil_report"):
            raise HTTPException(503, "ingestion service unavailable")
        await authorize(request, "soil_report_upload", {})
        try:
            ingest = service.ingest_soil_report
            result = await ingest(file.filename, data, file.content_type) if inspect.iscoroutinefunction(ingest) else await asyncio.to_thread(
                ingest, file.filename, data, file.content_type
            )
            return await result if hasattr(result, "__await__") else result
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code is not None:
                raise HTTPException(int(status_code), str(exc)) from exc
            raise

    document_categories = {
        "soil_report", "weather_climate", "crop_cultivation", "irrigation_water",
        "groundwater_quality", "farm_gis", "satellite_remote_sensing", "solar_energy",
        "machinery_infrastructure", "market_economics", "sensor_iot", "other",
    }

    @app.post("/api/v1/uploads/documents", status_code=202)
    async def upload_documents(request: Request, files: list[UploadFile] = File(...), metadata: str = Form(...)) -> Any:
        if service is None or not hasattr(service, "store_documents"):
            raise HTTPException(503, "durable document storage is not configured")
        try:
            entries = json.loads(metadata)
        except (TypeError, json.JSONDecodeError) as exc:
            raise HTTPException(422, "metadata must be a JSON array") from exc
        if not isinstance(entries, list) or len(entries) != len(files) or not files:
            raise HTTPException(422, "provide one metadata entry per uploaded file")
        prepared = []
        total_size = 0
        for file, item in zip(files, entries, strict=True):
            if not isinstance(item, dict) or item.get("category") not in document_categories:
                raise HTTPException(422, "each file requires a supported category")
            property_id = str(item.get("property_id", ""))
            plot_id = str(item.get("plot_id", "")) or None
            await authorize(request, "document_upload", {"property_id": property_id, "plot_id": plot_id})
            content_type = (file.content_type or "application/octet-stream").lower()
            data = await file.read(MAX_UPLOAD_BYTES + 1)
            total_size += len(data)
            if not data or len(data) > MAX_UPLOAD_BYTES or total_size > MAX_UPLOAD_BYTES:
                raise HTTPException(413, "document batch must be between 1 byte and 25 MB")
            if content_type == "application/pdf" and not data.startswith(b"%PDF-"):
                raise HTTPException(415, "file content does not match PDF declaration")
            image_signatures = {"image/png": b"\x89PNG\r\n\x1a\n", "image/jpeg": b"\xff\xd8\xff"}
            if content_type in image_signatures and not data.startswith(image_signatures[content_type]):
                raise HTTPException(415, "file content does not match image declaration")
            if content_type == "image/tiff" and not data.startswith((b"II*\x00", b"MM\x00*")):
                raise HTTPException(415, "file content does not match TIFF declaration")
            if content_type in {"text/csv", "text/plain"}:
                try:
                    data.decode("utf-8-sig")
                except UnicodeDecodeError as exc:
                    raise HTTPException(415, "text upload must be valid UTF-8") from exc
            elif content_type in {"application/json", "application/geo+json"}:
                try:
                    json.loads(data)
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise HTTPException(415, "JSON upload is invalid") from exc
            elif content_type == "application/zip" and not data.startswith((b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")):
                raise HTTPException(415, "file content does not match ZIP declaration")
            elif content_type not in {"application/pdf", "text/csv", "text/plain", "application/json", "application/geo+json", "application/zip", "image/png", "image/jpeg", "image/tiff"}:
                raise HTTPException(415, "unsupported document content type")
            scanner = getattr(service, "upload_scanner", None)
            if scanner is not None:
                clean = scanner(data, file.filename, content_type)
                if hasattr(clean, "__await__"):
                    clean = await clean
                if not clean:
                    raise HTTPException(422, "upload rejected by malware scanning hook")
            prepared.append({"metadata": item, "filename": file.filename or "upload", "content_type": content_type, "content": data})
        try:
            documents = await asyncio.to_thread(service.store_documents, prepared, request.state.principal)
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code is not None:
                raise HTTPException(int(status_code), str(exc)) from exc
            raise
        return {"documents": documents, "must_show": "Files are stored as IMPORTED; parser and validation review are pending."}

    @app.get("/api/v1/properties/{property_id}/documents")
    async def property_documents(request: Request, property_id: str) -> Any:
        await authorize(request, "documents_list", {"property_id": property_id})
        if service is None or not hasattr(service, "list_property_documents"):
            raise HTTPException(503, "durable document storage is not configured")
        records = await asyncio.to_thread(service.list_property_documents, property_id)
        return {"documents": records}

    @app.post("/api/v1/documents/{document_id}/parse")
    async def parse_document(request: Request, document_id: str) -> Any:
        await authorize(request, "document_review", {})
        if service is None or not hasattr(service, "parse_stored_document"):
            raise HTTPException(503, "category parser is not configured")
        try:
            return await asyncio.to_thread(service.parse_stored_document, document_id, request.state.principal)
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code is not None:
                raise HTTPException(int(status_code), str(exc)) from exc
            raise

    @app.post("/api/v1/documents/{document_id}/confirm")
    async def confirm_document(request: Request, document_id: str, payload: dict[str, Any]) -> Any:
        await authorize(request, "document_review", {})
        if service is None or not hasattr(service, "confirm_stored_document"):
            raise HTTPException(503, "document review is not configured")
        try:
            return await asyncio.to_thread(service.confirm_stored_document, document_id, payload, request.state.principal)
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code is not None:
                raise HTTPException(int(status_code), str(exc)) from exc
            raise

    @app.delete("/api/v1/documents/{document_id}")
    async def delete_document(request: Request, document_id: str) -> Any:
        await authorize(request, "document_delete", {})
        return await dispatch(request, "document_delete", {"document_id": document_id})

    @app.post("/api/v1/privacy/consent")
    async def privacy_consent(request: Request, payload: dict[str, Any]) -> Any:
        await authorize(request, "privacy_consent", {})
        purpose = str(payload.get("purpose", "")).strip()
        granted = payload.get("granted")
        if not purpose or len(purpose) > 120 or not isinstance(granted, bool):
            raise HTTPException(422, "purpose and boolean granted are required")
        return await asyncio.to_thread(service.record_privacy_consent, request.state.principal["sub"], purpose=purpose, granted=granted)

    @app.get("/api/v1/privacy/export")
    async def privacy_export(request: Request) -> Any:
        await authorize(request, "privacy_export", {})
        return await asyncio.to_thread(service.privacy_export, request.state.principal["sub"])

    @app.delete("/api/v1/privacy/data")
    async def privacy_delete(request: Request) -> Any:
        await authorize(request, "privacy_delete", {})
        return await asyncio.to_thread(service.privacy_delete, request.state.principal["sub"])

    return app
