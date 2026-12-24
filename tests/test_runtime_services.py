"""Runtime authentication and API persistence are integration-tested with real PostGIS."""
from dotenv import dotenv_values
from datetime import date
import json
from pathlib import Path
import time
from uuid import uuid4

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text

from farm_twin.api.routers import create_app
from farm_twin.core.config import Settings
from farm_twin.runtime_services import create_service


def test_missing_signing_secret_fails_closed(monkeypatch):
    monkeypatch.delenv("FARM_TWIN_JWT_SECRET", raising=False)
    monkeypatch.setattr("farm_twin.runtime_services.load_dotenv", lambda: None)
    monkeypatch.setattr("farm_twin.runtime_services.dotenv_values", lambda _: {"FARM_TWIN_JWT_SECRET": None})
    with pytest.raises(RuntimeError, match="FARM_TWIN_JWT_SECRET"):
        create_service()


@pytest.mark.skipif(not Settings().db.url, reason="database config is required")
def test_runtime_service_authenticates_seed_user_and_reads_postgis_property(research_engine, monkeypatch) -> None:
    from scripts.seed_demo import seed_demo

    isolated_url = research_engine.url.render_as_string(hide_password=False)
    monkeypatch.setenv("FARM_TWIN_DB__URL", isolated_url)
    seed_demo(isolated_url)
    engine = create_engine(Settings().db.url, connect_args={"connect_timeout": 1})
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT PostGIS_Version()"))
    except Exception:
        pytest.skip("requires live PostGIS")
    finally:
        engine.dispose()

    password = dotenv_values(".env.local-credentials")["FARM_TWIN_DEMO_FARMER_PASSWORD"]
    with TestClient(create_app(create_service())) as client:
        login = client.post("/api/v1/auth/demo-login", json={"username": "farmer", "password": password})
        assert login.status_code == 200
        token = login.json()["access_token"]
        properties = client.get("/api/v1/properties", headers={"Authorization": f"Bearer {token}"})
        assert properties.status_code == 200
        assert any("DEMO DATA" in item["name"] for item in properties.json())
        property_id = properties.json()[0]["id"]
        plots = client.get(f"/api/v1/properties/{property_id}/plots", headers={"Authorization": f"Bearer {token}"})
        assert plots.status_code == 200 and len(plots.json()) == 3
        plot_id = plots.json()[0]["id"]
        headers = {"Authorization": f"Bearer {token}"}
        plot_state = client.get(f"/api/v1/plots/{plot_id}/state?date=2026-11-30", headers=headers)
        assert plot_state.status_code == 200
        assert plot_state.json()["plot"]["id"] == plot_id
        assert plot_state.json()["state_provenance"] == "MISSING"
        requests = [
            client.get(f"/api/v1/plots/{plot_id}/zones", headers=headers),
            client.put(f"/api/v1/plots/{plot_id}/zones", headers=headers, json={"zones": []}),
            client.post("/api/v1/evaluate", headers=headers, json={"plot_id": plot_id}),
            client.post("/api/v1/spacing/plan", headers=headers, json={"plot_id": plot_id, "row_spacing_m": 0.6, "plant_spacing_m": 0.6}),
            client.post("/api/v1/hydraulics/design", headers=headers, json={"k": 1.0, "head_m": 10.0}),
            client.post("/api/v1/shading/evaluate", headers=headers, json={"plot_id": plot_id, "obstacles": [], "solar_elevation_deg": 45, "solar_azimuth_deg": 180}),
            client.post("/api/v1/emulator/what-if", headers=headers, json={"features": {}}),
            client.get("/api/v1/farmer/profile", headers=headers),
            client.put("/api/v1/farmer/profile", headers=headers, json={"language": "en"}),
            client.get("/api/v1/farmer/preferences", headers=headers),
            client.put("/api/v1/farmer/preferences", headers=headers, json={"risk_aversion": 2}),
        ]
        assert [response.status_code for response in requests] == [200] * 11, [response.text for response in requests]
        assert requests[2].json()["status"] == "geometry_evaluated"
        assert requests[2].json()["provenance"] == "ESTIMATED"
        assert requests[3].json()["provenance"] == "MODEL_PREDICTED"
        assert requests[4].json()["emitter_flow_lph"] == pytest.approx(10**0.5)
        assert requests[5].json()["sunlit_fraction"] == pytest.approx(1.0)
        assert requests[6].json()["status"] == "not_configured"
        assert requests[0].json()["zones"] == [] and requests[1].json()["zones"] == []

        quality = client.get(f"/api/v1/quality/{plot_id}", headers=headers)
        assert quality.status_code == 200
        assert quality.json()["completeness"] is None
        assert quality.json()["validation_status"] == "NOT_SCIENTIFICALLY_VALIDATED"
        assert client.get("/api/v1/calibration/status", headers=headers).json()["status"] in {
            "no_calibration_runs", "history_available",
        }
        admin_password = dotenv_values(".env.local-credentials")["FARM_TWIN_DEMO_ADMIN_PASSWORD"]
        admin_login = client.post("/api/v1/auth/demo-login", json={"username": "admin", "password": admin_password})
        assert admin_login.status_code == 200
        admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}
        assert client.get("/api/v1/calibration/history", headers=admin_headers).status_code == 200
        assert client.get("/api/v1/models", headers=headers).json() == []
        weather_response = client.get(
            "/api/v1/data/weather?lon=73.0243&lat=26.2389&start=2026-01-01&end=2026-01-01",
            headers=headers,
        )
        assert weather_response.status_code == 503
        assert "fabricated" in weather_response.json()["detail"]

        scenario_body = {
            "property_id": property_id, "name": f"coverage-{uuid4()}", "base_state_id": "demo-state",
            "horizon_years": 1, "plan": {"interventions": []},
            "weather": {"kind": "HISTORICAL_REPLAY", "n": 1}, "seed": 7,
        }
        created_scenario = client.post("/api/v1/scenarios", headers=headers, json=scenario_body)
        assert created_scenario.status_code == 200, created_scenario.text
        scenario_id = created_scenario.json()["id"]
        fetched_scenario = client.get(f"/api/v1/scenarios/{scenario_id}", headers=headers)
        assert fetched_scenario.status_code == 200
        updated_scenario = client.patch(
            f"/api/v1/scenarios/{scenario_id}", headers=headers, json={"name": "coverage-renamed"},
        )
        assert updated_scenario.status_code == 200
        assert updated_scenario.json()["name"] == "coverage-renamed"
        comparison = client.post(
            "/api/v1/scenarios/compare", headers=headers, json={"scenario_ids": [scenario_id]},
        )
        assert comparison.status_code == 200, comparison.text
        assert comparison.json()["paired"] is True
        deleted = client.delete(f"/api/v1/scenarios/{scenario_id}", headers=headers)
        assert deleted.status_code == 200 and deleted.json()["deleted"] is True

        optimization_key = f"runtime-optimize-{uuid4()}"
        optimized = client.post(
            "/api/v1/optimize", headers={**headers, "Idempotency-Key": optimization_key},
            json={"payoff": [[[5, 6], [3, 10]]], "capex": [[1, 2]], "budget": 2,
                  "alpha": 0.5, "risk_lambda": 0},
        )
        assert optimized.status_code == 200, optimized.text
        assert optimized.json()["status"] == "QUEUED"
        from farm_twin.api.jobs import PostgresJobQueue
        from farm_twin.runtime_services import create_worker

        session_factory, job_handlers = create_worker()
        job_id = optimized.json()["job_id"]
        for _ in range(300):
            with session_factory() as session, session.begin():
                claimed = PostgresJobQueue(session).claim(
                    limit=1, kind="optimize", idempotency_key=optimization_key,
                )
            if claimed:
                assert claimed[0].kind == "optimize"
                job_result = job_handlers["optimize"](dict(claimed[0].payload))
                with session_factory() as session, session.begin():
                    PostgresJobQueue(session).complete(claimed[0].id, job_result, attempt=claimed[0].attempts)
                break
            completed = client.get(f"/api/v1/jobs/{job_id}", headers=headers)
            if completed.status_code == 200 and completed.json()["status"] in {"SUCCEEDED", "FAILED"}:
                break
            time.sleep(0.1)
        completed = client.get(f"/api/v1/jobs/{job_id}", headers=headers)
        assert completed.status_code == 200
        assert completed.json()["status"] == "SUCCEEDED"
        assert completed.json()["result"]["option_indices"] == [1]

        root = Path(__file__).parent / "golden"
        weather = pd.read_csv(root / "tunis_climate.csv").rename(columns={
            "Date": "date", "MinTemp": "tmin_c", "MaxTemp": "tmax_c",
            "Precipitation": "rain_mm", "ReferenceET": "et0_mm",
        }).to_dict(orient="records")
        crop = json.loads((root / "wheat_params.json").read_text(encoding="utf-8"))
        crop = {key: value for key, value in crop.items() if isinstance(value, (int, float)) and value != -9}
        layers = [{"top_m": i * .2, "bottom_m": (i + 1) * .2, "theta": .22, "theta_dry": .05,
                   "theta_wp": .10, "theta_fc": .22, "theta_sat": .41, "ksat_mm_day": 1200, "tau": .78}
                  for i in range(10)]
        simulation_key = f"runtime-simulation-{uuid4()}"
        simulated = client.post(
            "/api/v1/simulate/season", headers={**headers, "Idempotency-Key": simulation_key},
            json={"weather": weather, "crop_parameters": crop, "soil": {"rew_mm": 7, "layers": layers},
                  "planting_date": date(1979, 10, 15).isoformat(), "irrigation_policy": {"mode": "RAINFED"}},
        )
        assert simulated.status_code == 202, simulated.text
        simulation_job_id = simulated.json()["job_id"]
        for _ in range(300):
            with session_factory() as session, session.begin():
                claimed = PostgresJobQueue(session).claim(
                    limit=1, kind="simulate_season", idempotency_key=simulation_key,
                )
            if claimed:
                simulation_result = job_handlers["simulate_season"](dict(claimed[0].payload))
                with session_factory() as session, session.begin():
                    PostgresJobQueue(session).complete(claimed[0].id, simulation_result, attempt=claimed[0].attempts)
                break
            simulation_completed = client.get(f"/api/v1/jobs/{simulation_job_id}", headers=headers)
            if simulation_completed.status_code == 200 and simulation_completed.json()["status"] in {"SUCCEEDED", "FAILED"}:
                break
            time.sleep(0.1)
        simulation_completed = client.get(f"/api/v1/jobs/{simulation_job_id}", headers=headers)
        assert simulation_completed.status_code == 200
        assert simulation_completed.json()["status"] == "SUCCEEDED"
        assert simulation_completed.json()["result"]["engine_id"] == "aquacrop_ospy"

        today = client.post("/api/v1/coach/today", headers=headers, json={})
        assert today.status_code == 200, today.text
        assert today.json()["cards"][0]["banner"]
        thread_id = f"demo-{uuid4()}"
        chat = client.post("/api/v1/agent/chat", headers=headers,
                           json={"thread_id": thread_id, "message": "Summarize my demo farm status."})
        assert chat.status_code == 200, chat.text
        assert "event: message" in chat.text and "DEMO DATA" in chat.text
        from farm_twin.db.models import AgentCheckpointORM

        with session_factory() as session:
            saved_checkpoint = session.scalar(select(AgentCheckpointORM).where(AgentCheckpointORM.thread_id == thread_id))
            assert saved_checkpoint is not None
            assert saved_checkpoint.metadata_json["provider"] == "fake"

        from farm_twin.db.models import RecommendationORM

        recommendation_id = uuid4()
        with session_factory() as session, session.begin():
            session.add(RecommendationORM(
                id=recommendation_id, summary="DEMO approval test", expected={}, evidence_refs=[],
                assumptions=["DEMO DATA"], status="PENDING",
            ))
        approved = client.post(
            f"/api/v1/recommendations/{recommendation_id}/approve", headers=headers,
            json={"note": "approved in demo"},
        )
        assert approved.status_code == 200, approved.text
        assert approved.json()["decision"] == "APPROVED"
