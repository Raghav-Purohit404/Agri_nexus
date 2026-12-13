"""Review-first CSV/XLSX imports for farm evidence and configurable economics.

Tabular imports create candidates with IMPORTED provenance. They are never directly
persisted as observations; each row remains pending explicit review.
"""
from __future__ import annotations

import csv
import hashlib
import io
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# field: (kind, required, low, high). Bounds are physical validation limits, not
# agronomic defaults. Market/electricity values are inputs and are never filled here.
SCHEMAS: dict[str, dict[str, tuple[str, bool, float | None, float | None]]] = {
    "soil_report": {
        "plot_id": ("text", True, None, None), "observed_at": ("date", True, None, None),
        "depth_top_m": ("number", True, 0, 10), "depth_bottom_m": ("number", True, 0, 10),
        "ph": ("number", False, 0, 14), "ec_ds_m": ("number", False, 0, 100),
        "organic_carbon_pct": ("number", False, 0, 100), "available_n_kg_ha": ("number", False, 0, 100000),
        "available_p_kg_ha": ("number", False, 0, 100000), "available_k_kg_ha": ("number", False, 0, 100000),
        "sand_pct": ("number", False, 0, 100), "silt_pct": ("number", False, 0, 100), "clay_pct": ("number", False, 0, 100),
    },
    "water_analysis": {
        "sample_id": ("text", True, None, None), "observed_at": ("date", True, None, None),
        "ec_ds_m": ("number", False, 0, 100), "ph": ("number", False, 0, 14), "sar": ("number", False, 0, 1000),
        "boron_mg_l": ("number", False, 0, 1000), "sodium_mg_l": ("number", False, 0, 100000),
    },
    "yield_history": {
        "plot_id": ("text", True, None, None), "crop": ("text", True, None, None),
        "harvest_date": ("date", True, None, None), "yield_t_ha": ("number", True, 0, 100),
        "harvested_area_m2": ("number", False, 0, 1e9),
    },
    "tariff": {"provider": ("text", True, None, None), "effective_from": ("date", True, None, None), "inr_kwh": ("number", True, 0, None)},
    "mandi_prices": {"market": ("text", True, None, None), "commodity": ("text", True, None, None), "observed_on": ("date", True, None, None), "price_inr_per_quintal": ("number", True, 0, None)},
    "par": {"observed_at": ("date", True, None, None), "par_mj_m2_day": ("number", True, 0, 100)},
    "canopy": {"observed_at": ("date", True, None, None), "cover_fraction": ("number", True, 0, 1)},
    "soil_moisture": {"observed_at": ("date", True, None, None), "depth_m": ("number", True, 0, 10), "theta_m3_m3": ("number", True, 0, 1)},
}


def _parse_value(raw: Any, kind: str) -> Any:
    if raw is None or str(raw).strip() == "":
        return None
    value = str(raw).strip()
    if kind == "number":
        return float(value)
    if kind == "date":
        # Preserve dates as ISO strings, rejecting ambiguous locale date formats.
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date().isoformat()
    return value


def validate_record(category: str, record: dict[str, Any]) -> list[dict[str, str]]:
    category = category.casefold()
    if category not in SCHEMAS:
        raise ValueError(f"unsupported import category: {category}")
    issues: list[dict[str, str]] = []
    schema = SCHEMAS[category]
    for field, (kind, required, low, high) in schema.items():
        value = record.get(field)
        if value is None:
            if required:
                issues.append({"code": "missing_required", "field": field, "message": f"Required value {field} is missing"})
            continue
        if kind == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                issues.append({"code": "invalid_number", "field": field, "message": f"{field} must be a finite number"})
            elif (low is not None and value < low) or (high is not None and value > high):
                issues.append({"code": "out_of_range", "field": field, "message": f"{field} is outside physical validation bounds"})
    if category == "soil_report" and all(record.get(f) is not None for f in ("sand_pct", "silt_pct", "clay_pct")):
        if abs(sum(record[f] for f in ("sand_pct", "silt_pct", "clay_pct")) - 100) > 2:
            issues.append({"code": "texture_sum", "field": "sand_pct,silt_pct,clay_pct", "message": "Texture fractions must sum to 100 +/- 2%"})
    if category == "soil_report" and record.get("depth_top_m") is not None and record.get("depth_bottom_m") is not None:
        if record["depth_bottom_m"] <= record["depth_top_m"]:
            issues.append({"code": "invalid_depth_interval", "field": "depth_bottom_m", "message": "Depth bottom must be greater than depth top"})
    return issues


def _read_rows(data: bytes, filename: str) -> list[dict[str, Any]]:
    suffix = Path(filename).suffix.casefold()
    if suffix == ".csv":
        return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    if suffix in {".xlsx", ".xlsm"}:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise RuntimeError("XLSX import requires the pinned openpyxl dependency") from exc
        workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        sheet = workbook.active
        values = sheet.iter_rows(values_only=True)
        headers = next(values, None)
        if not headers:
            return []
        names = [str(name).strip() if name is not None else "" for name in headers]
        return [dict(zip(names, row)) for row in values]
    raise ValueError("tabular import supports CSV and XLSX/XLSM files")


def import_tabular(data: bytes, *, filename: str, category: str, dataset_id: str | None) -> dict[str, Any]:
    """Parse rows with range checks and provenance; require explicit review to commit."""
    category = category.casefold()
    if category not in SCHEMAS:
        raise ValueError(f"unsupported import category: {category}")
    content_hash = hashlib.sha256(data).hexdigest()
    resolved_dataset_id = dataset_id or content_hash
    rows = _read_rows(data, filename)
    records: list[dict[str, Any]] = []
    all_issues: list[dict[str, str]] = []
    for index, raw in enumerate(rows, start=2):
        record: dict[str, Any] = {}
        for field, spec in SCHEMAS[category].items():
            raw_value = raw.get(field)
            try:
                record[field] = _parse_value(raw_value, spec[0])
            except (ValueError, TypeError):
                record[field] = None
                message = "NOT MEASURED: value is absent" if str(raw_value).strip().upper() in {"NOT_MEASURED", "NOT MEASURED", "NA", "N/A"} else f"Invalid {spec[0]} value"
                all_issues.append({"code": "invalid_value", "row": str(index), "field": field, "message": message})
        issues = validate_record(category, record)
        all_issues.extend({**issue, "row": str(index)} for issue in issues)
        record["review_status"] = "PENDING_CONFIRMATION"
        record["provenance"] = {
            "source": "IMPORTED", "method": f"tabular:{Path(filename).suffix.lower()}",
            "dataset_id": resolved_dataset_id, "sha256": content_hash,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
        }
        records.append(record)
    return {"status": "REVIEW_REQUIRED", "records": records, "issues": all_issues, "dataset_id": resolved_dataset_id, "source_sha256": content_hash, "must_show": True}
