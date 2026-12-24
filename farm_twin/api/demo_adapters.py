"""Database-persisted API adapters for the interactive demo operations."""
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from farm_twin.db.models import PlotORM, UserDataORM


def _plot(session: Session, plot_id: str) -> PlotORM:
    from farm_twin.api.service import SQLApplicationService

    row = session.get(PlotORM, SQLApplicationService._uuid(plot_id))
    if row is None:
        raise ValueError("plot not found")
    return row


def _plot_geometry(plot: PlotORM) -> Any:
    from geoalchemy2.elements import WKBElement, WKTElement
    from geoalchemy2.shape import to_shape

    if not isinstance(plot.geom, (WKBElement, WKTElement)):
        raise ValueError("plot geometry is missing or invalid")
    return to_shape(plot.geom)


def _stored(session: Session, user_id: str, key: str, value: Any = None, *, write: bool = False) -> Any:
    identity = (user_id, key)
    row = session.get(UserDataORM, identity)
    if write:
        if row is None:
            session.add(UserDataORM(user_id=user_id, key=key, value=value))
        else:
            row.value = value
        return value
    return row.value if row is not None else {}


def dispatch_demo_operation(
    *, session: Session, path: dict[str, str], query: dict[str, str], payload: dict[str, Any],
    actor: str, idempotency_key: str | None,
) -> dict[str, Any]:
    """Run a tested domain kernel or persist settings; never invent missing science inputs."""
    from farm_twin.api.service import APIServiceError

    operation = query.get("_operation", "")
    if operation == "optimize":
        from farm_twin.api.jobs import PostgresJobQueue

        if not idempotency_key:
            raise APIServiceError(400, "Idempotency-Key is required for optimization jobs")
        return PostgresJobQueue(session).enqueue(actor, "optimize", payload, idempotency_key)
    if operation in {"farmer_profile_get", "farmer_profile_update", "farmer_preferences_get", "farmer_preferences_update"}:
        category = "profile" if "profile" in operation else "preferences"
        write = operation.endswith("_update")
        value = dict(payload) if write else None
        return {category: _stored(session, actor, f"farmer:{category}", value, write=write)}
    if operation in {"zones_get", "zones_replace"}:
        plot_id = path["plot_id"]
        _plot(session, plot_id)
        write = operation == "zones_replace"
        value = dict(payload) if write else None
        result = _stored(session, actor, f"plot:{plot_id}:zones", value, write=write)
        return {"plot_id": plot_id, "zones": result.get("zones", [])}
    if operation == "evaluate":
        plot = _plot(session, str(payload.get("plot_id", "")))
        return {
            "plot_id": payload["plot_id"], "area_m2": plot.area_m2,
            "provenance": "ESTIMATED", "must_show": plot.metadata_json.get("must_show", "DEMO DATA"),
            "status": "geometry_evaluated", "scientific_validation": "NOT_VALIDATED",
        }
    if operation == "spacing_plan":
        from pyproj import Transformer
        from farm_twin.spacing.engine import PlantingGridEngine

        plot = _plot(session, str(payload["plot_id"]))
        transformer = Transformer.from_crs(4326, 32643, always_xy=True)
        geometry = _plot_geometry(plot)
        coords = [transformer.transform(x, y) for x, y in geometry.exterior.coords]
        points, info = PlantingGridEngine().generate_grid(
            coords, float(payload["row_spacing_m"]), float(payload["plant_spacing_m"]),
            float(payload.get("border_setback_m", 0.5)),
        )
        return {"plot_id": str(payload["plot_id"]), "points_local_m": points, **info,
                "provenance": "MODEL_PREDICTED", "must_show": plot.metadata_json.get("must_show", "DEMO DATA")}
    if operation == "hydraulics_design":
        from farm_twin.models.hydraulics.drip import emitter_discharge_lph

        required = {"k", "head_m"}
        if not required.issubset(payload):
            raise APIServiceError(422, "k and head_m are required hydraulics inputs")
        return {"emitter_flow_lph": emitter_discharge_lph(float(payload["k"]), float(payload["head_m"]), float(payload.get("x", 0.5))),
                "provenance": "MODEL_PREDICTED"}
    if operation == "shading_evaluate":
        from pyproj import Transformer
        from shapely.geometry import shape
        from shapely.ops import transform
        from farm_twin.models.solar.shading import Obstacle3D, plot_sunlit_fraction

        plot = _plot(session, str(payload["plot_id"]))
        transformer = Transformer.from_crs(4326, 32643, always_xy=True)
        geometry = transform(transformer.transform, _plot_geometry(plot))
        obstacles = [Obstacle3D(transform(transformer.transform, shape(item["footprint"])), float(item["height_m"]))
                     for item in payload.get("obstacles", [])]
        fraction = plot_sunlit_fraction(geometry, obstacles, float(payload["solar_elevation_deg"]), float(payload["solar_azimuth_deg"]))
        return {"sunlit_fraction": fraction, "provenance": "MODEL_PREDICTED"}
    if operation == "emulator_what_if":
        return {"status": "not_configured", "reason": "no trained emulator is registered; refusing to fabricate a prediction"}
    raise APIServiceError(422, f"no demo adapter for operation {operation}")

