"""Concrete PostGIS-backed runtime composition for local/demo deployments."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from collections.abc import AsyncIterator, Callable
from typing import Any

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from dotenv import dotenv_values, load_dotenv

from farm_twin.api.service import SQLApplicationService
from farm_twin.core.config import Settings
from farm_twin.db.models import DemoAccountORM
from farm_twin.api.demo_adapters import dispatch_demo_operation


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _unb64(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def _check_password(password: str, encoded: str) -> bool:
    try:
        algorithm, cost, salt_text, digest_text = encoded.split("$", 3)
        if algorithm != "scrypt":
            return False
        salt, expected = _unb64(salt_text), _unb64(digest_text)
        actual = hashlib.scrypt(password.encode(), salt=salt, n=int(cost), r=8, p=1)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def create_service() -> SQLApplicationService:
    """Build API repositories/services with one shared SQLAlchemy session factory."""
    load_dotenv()
    secret = os.environ.get("FARM_TWIN_JWT_SECRET") or dotenv_values(".env").get("FARM_TWIN_JWT_SECRET") or ""
    if len(secret) < 32:
        raise RuntimeError("FARM_TWIN_JWT_SECRET must contain at least 32 characters")
    settings = Settings()
    engine = create_engine(settings.db.url, pool_pre_ping=True)
    sessions = sessionmaker(engine, class_=Session, expire_on_commit=False)

    def sign(payload: dict[str, Any]) -> str:
        encoded = _b64(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode())
        signature = hmac.new(secret.encode(), encoded.encode(), hashlib.sha256).digest()
        return encoded + "." + _b64(signature)

    def verify(token: str) -> dict[str, Any] | None:
        try:
            encoded, signature = token.split(".", 1)
            expected = hmac.new(secret.encode(), encoded.encode(), hashlib.sha256).digest()
            if not hmac.compare_digest(expected, _unb64(signature)):
                return None
            payload = json.loads(_unb64(encoded))
            return payload if int(payload.get("exp", 0)) > int(time.time()) else None
        except (ValueError, TypeError, json.JSONDecodeError):
            return None

    def login(username: str, password: str) -> dict[str, Any] | None:
        if not username or not password:
            return None
        with sessions() as session:
            account = session.get(DemoAccountORM, username)
            if account is None or not _check_password(password, account.password_hash):
                return None
            payload = {
                "sub": account.username,
                "roles": [account.role],
                "property_ids": account.property_ids,
                "iat": int(time.time()),
                "exp": int(time.time()) + 12 * 60 * 60,
            }
        return {"access_token": sign(payload), "token_type": "bearer", "expires_in": 43200}

    def coach_today(_payload: dict[str, Any], _principal: Any) -> dict[str, Any]:
        from farm_twin.coach.today import build_today

        return build_today({}, demo=True).model_dump(mode="json")

    def agent_stream(payload: dict[str, Any], principal: Any) -> AsyncIterator[dict[str, Any]]:
        from uuid import uuid4
        from farm_twin.agents.fake_llm import FakeLLM
        from farm_twin.db.mlops_repositories import PostgresCheckpointStore

        thread_id = str(payload.get("thread_id") or f"demo-{uuid4()}")
        user_text = str(payload.get("message", ""))
        if not user_text.strip():
            raise ValueError("message is required")
        reply = FakeLLM(["DEMO DATA: I can help review the illustrative farm record. No field measurements or validated crop predictions are represented in this response."]).invoke(user_text)
        with sessions() as session, session.begin():
            PostgresCheckpointStore(session).put(
                thread_id, str(uuid4()),
                {"message": user_text, "reply": reply, "user_id": principal["sub"]},
                {"provider": "fake", "demo": True},
            )

        async def events() -> AsyncIterator[dict[str, Any]]:
            yield {"type": "message", "thread_id": thread_id, "text": reply, "provider": "fake",
                   "must_show": "DEMO DATA"}

        return events()

    operations = (
        "zones_get", "zones_replace", "evaluate", "spacing_plan", "hydraulics_design", "optimize",
        "shading_evaluate", "emulator_what_if", "farmer_profile_get", "farmer_profile_update",
        "farmer_preferences_get", "farmer_preferences_update",
    )
    def adapter_for(operation: str) -> Callable[..., Any]:
        def invoke(**kwargs: Any) -> Any:
            adapter_kwargs = dict(kwargs)
            adapter_kwargs["query"] = {**kwargs["query"], "_operation": operation}
            return dispatch_demo_operation(**adapter_kwargs)
        return invoke

    handlers = {operation: adapter_for(operation) for operation in operations}
    return SQLApplicationService(
        sessions, authenticate_token=verify, demo_login=login, coach_today_handler=coach_today,
        agent_stream_handler=agent_stream, job_handlers=handlers,
    )


def create_worker() -> tuple[Callable[[], Session], dict[str, Any]]:
    """Return the same real PostGIS sessions and non-mocked scientific job handlers."""
    from farm_twin.api.demo_workers import run_optimization_job, run_simulation_job
    from farm_twin.research.api import research_job
    from farm_twin.research.worker import run_chunks

    service = create_service()
    prediction_sessions = research_sessions("prediction")
    if prediction_sessions is None and os.environ.get("FARM_TWIN_REQUIRE_RESEARCH_ROLE") == "1":
        raise RuntimeError("FARM_TWIN_PREDICTION_DB_URL is required for research workers")
    research_factory = prediction_sessions or service.session_factory
    return service.session_factory, {
        "simulate_season": run_simulation_job,
        "optimize": run_optimization_job,
        "research_run": research_job,
        "research_chunks": lambda payload: run_chunks(payload, research_factory),
    }


def research_sessions(kind: str) -> sessionmaker[Session] | None:
    """Create a separately verified database pool when a research account is configured."""
    from farm_twin.db.research_permissions import identifier, verify_research_account

    if kind not in {"prediction", "evaluation"}:
        raise ValueError("unknown research account kind")
    url = os.environ.get(f"FARM_TWIN_{kind.upper()}_DB_URL")
    if not url:
        return None
    schema = os.environ.get("FARM_TWIN_RESEARCH_SCHEMA", "public")
    identifier(schema)
    engine = create_engine(url, pool_pre_ping=True, connect_args={"options": f"-csearch_path={schema},public"})
    try:
        verify_research_account(engine, schema=schema, kind=kind)
    except Exception:
        engine.dispose()
        raise
    info = {"research_lease_schema": schema} if kind == "prediction" else {}
    return sessionmaker(engine, class_=Session, expire_on_commit=False, info=info)
