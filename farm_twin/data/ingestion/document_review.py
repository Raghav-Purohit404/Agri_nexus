"""Category-aware, review-first parsing for uploaded farm records.

Parsers produce candidate fields only. They never write observations; a human
must confirm the candidates before application code may persist measurements.
Text extraction from OCR is marked low confidence and every value is pending.
"""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class FieldCandidate:
    field: str
    value: str | float
    unit: str | None
    confidence: float
    needs_confirmation: bool
    source: str


FIELDS: dict[str, dict[str, tuple[str, ...]]] = {
    "soil_report": {
        "ph": ("ph", "soil ph"), "electrical_conductivity": ("ec", "ec (ds/m)", "ece", "electrical conductivity"),
        "organic_carbon": ("oc", "organic carbon", "oc (%)"), "nitrogen": ("available n", "available nitrogen", "n (kg/ha)"),
        "phosphorus": ("available p", "olsen p", "bray p"), "potassium": ("available k", "exchangeable k"),
        "sand": ("sand", "sand %"), "silt": ("silt", "silt %"), "clay": ("clay", "clay %"),
    },
    "irrigation_water": {
        "water_volume": ("volume", "water volume", "irrigation volume"), "irrigation_date": ("date", "irrigation date"),
        "irrigation_method": ("method", "irrigation method"), "source": ("source", "water source"),
    },
    "groundwater_quality": {
        "electrical_conductivity": ("ec", "ec (ds/m)", "electrical conductivity"), "ph": ("ph", "water ph"),
        "sodium": ("sodium", "na"), "calcium": ("calcium", "ca"), "magnesium": ("magnesium", "mg"),
        "boron": ("boron", "b", "boron mg/l", "boron mg/l"), "sar": ("sar", "sodium adsorption ratio"),
    },
    "crop_cultivation": {
        "crop": ("crop", "crop name"), "cultivar": ("cultivar", "variety"), "sowing_date": ("sowing date", "planting date"),
        "harvest_date": ("harvest date",), "yield": ("yield", "harvest yield"), "yield_unit": ("yield unit", "unit"),
        "area": ("area", "harvested area"),
    },
}

_UNIT = re.compile(r"\(([^()]*(?:%|mm|m3|m³|kg/ha|mg/kg|ppm|ds/m|mS/cm)[^()]*)\)", re.I)
_NUMBER = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)")


def parse_document(category: str, filename: str, content_type: str, data: bytes) -> dict[str, Any]:
    """Parse CSV rows or searchable text into conservative review candidates."""
    if category not in FIELDS:
        return {"status": "UNSUPPORTED_CATEGORY", "candidates": [], "warnings": ["No parser is configured for this document category."], "must_show": True}
    text: str | None = None
    ocr = False
    if content_type == "text/csv" or filename.lower().endswith(".csv"):
        text = data.decode("utf-8-sig")
        rows = list(csv.DictReader(io.StringIO(text)))
        candidates = _parse_rows(category, rows)
    elif content_type == "text/plain" or filename.lower().endswith(".txt"):
        text = data.decode("utf-8-sig")
        candidates = _parse_text(category, text)
    elif content_type == "application/pdf" or filename.lower().endswith(".pdf"):
        import pdfplumber
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        if text.strip():
            candidates = _parse_text(category, text)
        else:
            return {"status": "OCR_UNAVAILABLE", "candidates": [], "warnings": ["Scanned PDF rasterization/OCR is not configured; values were not inferred."], "must_show": True}
    elif content_type in {"image/png", "image/jpeg", "image/tiff"}:
        from PIL import Image
        import pytesseract
        try:
            text = pytesseract.image_to_string(Image.open(io.BytesIO(data)))
        except pytesseract.TesseractNotFoundError:
            return {"status": "OCR_UNAVAILABLE", "candidates": [], "warnings": ["Tesseract OCR binary is not installed; no text was guessed."], "must_show": True}
        ocr = True
        candidates = _parse_text(category, text)
    else:
        return {"status": "UNSUPPORTED_FORMAT", "candidates": [], "warnings": ["Only CSV, text, and searchable PDF parsing are configured."], "must_show": True}
    if ocr:
        candidates = [FieldCandidate(c.field, c.value, c.unit, min(c.confidence, 0.35), True, "OCR") for c in candidates]
    return {
        "status": "REVIEW_REQUIRED" if candidates else "NO_FIELDS_FOUND",
        "candidates": [c.__dict__ for c in candidates],
        "warnings": ["Extracted values are candidates, not observations. Confirm each field and its units before use."],
        "must_show": True,
    }


def _parse_rows(category: str, rows: list[dict[str, str]]) -> list[FieldCandidate]:
    fields = FIELDS[category]
    candidates: list[FieldCandidate] = []
    for row in rows:
        normalized = [(re.sub(r"\s*\([^)]*\)", "", str(key).strip().casefold()).strip(), str(key), value)
                      for key, value in row.items() if key is not None]
        for field, aliases in fields.items():
            match = next(((original, value) for key, original, value in normalized if key in aliases), None)
            header, raw_value = match if match else (None, None)
            value = (raw_value or "").strip()
            if not value:
                continue
            numeric = _NUMBER.fullmatch(value)
            unit_match = _UNIT.search(header or "")
            candidates.append(FieldCandidate(field, float(value) if numeric else value, unit_match.group(1) if unit_match else None, 0.9, True, header or "CSV"))
    return candidates


def _parse_text(category: str, text: str) -> list[FieldCandidate]:
    candidates: list[FieldCandidate] = []
    for line in text.splitlines():
        key, separator, raw = line.partition(":")
        if not separator:
            key, separator, raw = line.partition("=")
        if not separator:
            continue
        normalized = key.strip().casefold()
        field = next((name for name, aliases in FIELDS[category].items() if normalized in aliases), None)
        if field is None:
            continue
        value_text = raw.strip()
        number = _NUMBER.search(value_text)
        unit_match = _UNIT.search(key)
        value: str | float = float(number.group()) if number else value_text
        candidates.append(FieldCandidate(field, value, unit_match.group(1) if unit_match else None, 0.6, True, key.strip()))
    return candidates
