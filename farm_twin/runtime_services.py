"""Concrete PostGIS-backed runtime composition for local/demo deployments."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from dotenv import dotenv_values

from farm_twin.api.service import SQLApplicationService
from farm_twin.core.config import Settings
from farm_twin.db.models import DemoAccountORM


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
    secret = os.environ.get("FARM_TWIN_JWT_SECRET") or dotenv_values(".env").get("FARM_TWIN_JWT_SECRET", "")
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

    return SQLApplicationService(sessions, authenticate_token=verify, demo_login=login)
