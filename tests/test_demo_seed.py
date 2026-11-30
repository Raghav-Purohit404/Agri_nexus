"""Idempotent demonstration seed integration tests; these use the real PostGIS container."""
from pathlib import Path

import pytest
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session

from farm_twin.core.config import Settings
from farm_twin.db.models import PlotORM, PropertyORM
from scripts.seed_demo import seed_demo


DB_URL = Settings().db.url


def _db_available() -> bool:
    try:
        engine = create_engine(DB_URL, connect_args={"connect_timeout": 1})
        with engine.connect() as connection:
            connection.execute(text("SELECT PostGIS_Version()"))
        engine.dispose()
        return True
    except Exception:
        return False


@pytest.mark.skipif(not _db_available(), reason="requires the real PostGIS container")
def test_demo_seed_is_restart_safe_and_carries_estimated_provenance() -> None:
    result_a = seed_demo()
    result_b = seed_demo()
    assert result_a["property_id"] == result_b["property_id"]
    assert result_a["plot_ids"] == result_b["plot_ids"]
    assert set(result_a["accounts"]) == {"farmer", "adviser", "viewer", "admin"}
    assert Path(".env.local-credentials").exists()

    engine = create_engine(DB_URL)
    with Session(engine) as session:
        prop = session.get(PropertyORM, result_a["property_id"])
        plots = list(session.scalars(select(PlotORM).where(PlotORM.property_id == result_a["property_id"]).order_by(PlotORM.name)))
        counts = session.execute(text("SELECT count(*) FROM demo_account")).scalar_one()
        assert counts >= 4
        assert prop is not None and "DEMO DATA" in prop.metadata_json["must_show"]
        assert prop.metadata_json["provenance"] == "ESTIMATED"
        assert [round(plot.area_m2 / 0.09290304) for plot in plots] == [800, 600, 1300]
        assert all(plot.metadata_json["provenance"] == "ESTIMATED" for plot in plots)
        assert all("DEMO DATA" in plot.metadata_json["must_show"] for plot in plots)
    engine.dispose()
