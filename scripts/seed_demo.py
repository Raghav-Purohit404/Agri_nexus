"""Idempotently seed a clearly illustrative Jodhpur property on the configured PostGIS DB."""

from __future__ import annotations

import base64
import hashlib
from pathlib import Path
import secrets
from uuid import NAMESPACE_URL, uuid5

from dotenv import dotenv_values
from geoalchemy2.shape import from_shape
from pyproj import Transformer
from shapely.geometry import Point, Polygon
from shapely.ops import transform
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from farm_twin.core.config import Settings
from farm_twin.db.models import DemoAccountORM, PlotORM, PropertyORM

CREDENTIALS = Path(".env.local-credentials")
DEMO_PROPERTY_ID = uuid5(NAMESPACE_URL, "farm-twin-demo-jodhpur-property-v1")
DEMO_LABEL = "DEMO DATA — illustrative geometry; not surveyed"
PLOT_SIZES_SQFT = (("Plot A", 800), ("Plot B", 600), ("Plot C", 1300))
ROLES = {
    "farmer": "FARMER",
    "adviser": "AGRONOMIST_ADVISOR",
    "viewer": "VIEWER",
    "admin": "ADMIN",
}


def _scrypt(password: str, salt: bytes) -> str:
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return "scrypt$16384$" + base64.urlsafe_b64encode(salt).decode() + "$" + base64.urlsafe_b64encode(derived).decode()


def _credentials() -> dict[str, str]:
    current = dotenv_values(CREDENTIALS) if CREDENTIALS.exists() else {}
    credentials = {role: current.get(f"FARM_TWIN_DEMO_{role.upper()}_PASSWORD") or secrets.token_urlsafe(24)
                  for role in ROLES}
    lines = ["# Local development credentials. Do not commit this file."]
    lines.extend(f"FARM_TWIN_DEMO_{role.upper()}_PASSWORD={password}" for role, password in credentials.items())
    CREDENTIALS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return credentials


def seed_demo(database_url: str | None = None) -> dict[str, object]:
    """Upsert stable demo property, plots, and password-hashed role accounts."""
    url = database_url or Settings().db.url
    engine = create_engine(url, pool_pre_ping=True)
    credentials = _credentials()
    forward = Transformer.from_crs(4326, 32643, always_xy=True)
    inverse = Transformer.from_crs(32643, 4326, always_xy=True)
    longitude, latitude = 73.0243, 26.2389
    center_x, center_y = forward.transform(longitude, latitude)
    sizes = [(name, sqft, (sqft * 0.09290304) ** 0.5) for name, sqft in PLOT_SIZES_SQFT]
    total_width = sum(side for _, _, side in sizes)
    cursor = center_x - total_width / 2
    metadata = {
        "provenance": "ESTIMATED",
        "method": "Illustrative contiguous square polygons sized from the requested square-foot areas in UTM EPSG:32643",
        "uncertainty": "Boundary position and shape are not surveyed; area is nominal from the supplied square-foot value",
        "must_show": DEMO_LABEL,
    }
    property_ids = [f"property_{DEMO_PROPERTY_ID}"]
    plot_ids: list[str] = []
    with Session(engine) as session, session.begin():
        prop = session.get(PropertyORM, DEMO_PROPERTY_ID)
        if prop is None:
            prop = PropertyORM(
                id=DEMO_PROPERTY_ID, name="DEMO DATA — Jodhpur Farm Twin", owner_id="demo-farmer",
                country_iso="IN", region_code="IN-RJ", tz="Asia/Kolkata",
                ref_point=from_shape(Point(longitude, latitude), srid=4326), local_epsg=32643,
                currency="INR", land_unit_factors={"sqft_to_m2": 0.09290304}, metadata_json=metadata,
            )
            session.add(prop)
        else:
            prop.metadata_json = metadata
        session.flush()
        for index, (name, sqft, side) in enumerate(sizes, start=1):
            identifier = uuid5(NAMESPACE_URL, f"farm-twin-demo-jodhpur-plot-{index}-v1")
            plot_ids.append(str(identifier))
            polygon_m = Polygon([
                (cursor, center_y - side / 2), (cursor + side, center_y - side / 2),
                (cursor + side, center_y + side / 2), (cursor, center_y + side / 2),
                (cursor, center_y - side / 2),
            ])
            geometry = transform(inverse.transform, polygon_m)
            row = session.get(PlotORM, identifier)
            values = {
                "property_id": DEMO_PROPERTY_ID,
                "name": f"DEMO {name} ({sqft} sqft)",
                "geom": from_shape(geometry, srid=4326),
                "area_m2": sqft * 0.09290304,
                "eligible_uses": ["CROPLAND", "FALLOW"],
                "land_use": "CROPLAND",
                "metadata_json": {**metadata, "nominal_area_sqft": sqft, "area_m2": sqft * 0.09290304},
            }
            if row is None:
                row = PlotORM(id=identifier, **values)
                session.add(row)
            else:
                for key, value in values.items():
                    setattr(row, key, value)
            cursor += side
        session.flush()
        for username, role in ROLES.items():
            row = session.get(DemoAccountORM, username)
            password = credentials[username]
            salt = hashlib.sha256(f"farm-twin-demo:{username}:v1".encode("utf-8")).digest()[:16]
            encoded = _scrypt(password, salt)
            account_values = {
                "role": role,
                "password_hash": encoded,
                "property_ids": ["*"] if role == "ADMIN" else property_ids,
            }
            if row is None:
                session.add(DemoAccountORM(username=username, **account_values))
            else:
                row.role = role
                row.password_hash = encoded
                row.property_ids = account_values["property_ids"]
    engine.dispose()
    return {"property_id": DEMO_PROPERTY_ID, "plot_ids": plot_ids, "accounts": ROLES.copy()}


if __name__ == "__main__":
    result = seed_demo()
    print(f"Seeded {result['property_id']} with {len(result['plot_ids'])} demo plots and {len(result['accounts'])} role accounts.")
    print(f"Credentials are stored in ignored file: {CREDENTIALS}")
