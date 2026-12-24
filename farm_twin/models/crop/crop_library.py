"""
FILE: farm_twin/models/crop/crop_library.py
PURPOSE: Versioned crop parameter library with provenance and a validation status per crop. Parameters are NEVER silently invented.
"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field, model_validator

from farm_twin.core.errors import MissingDataError


class CropParams(BaseModel):
    crop_id: str
    variety: str | None = None
    status: str = "SUPPORTED_REFERENCE"
    validated: bool = False
    source: str = "AQUACROP_LIBRARY"
    analog_crop: str | None = None
    placeholder_params: list[str] = Field(default_factory=list)
    parameters: dict[str, float | None] = Field(default_factory=dict)
    units: dict[str, str] = Field(default_factory=dict)
    confidence: dict[str, float | None] = Field(default_factory=dict)
    citation: str | None = None
    overrides_by_level: dict[str, dict[str, float]] = Field(default_factory=dict)
    needs_calibration: bool = True

    @model_validator(mode="after")
    def placeholder_status(self) -> "CropParams":
        if self.status == "PLACEHOLDER":
            self.validated = False
            self.needs_calibration = True
        return self


def _load_wheat() -> CropParams:
    path = Path(__file__).resolve().parents[3] / "tests" / "golden" / "wheat_params.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    parameters: dict[str, float | None] = {}
    for name, value in raw.items():
        if isinstance(value, (int, float)):
            parameters[name] = None if float(value) == -9 else float(value)
    return CropParams(
        crop_id="wheat",
        parameters=parameters,
        status="REFERENCE_PARAMS_UNVALIDATED",
        validated=False,
        source="AQUACROP_LIBRARY",
        citation="tests/golden/wheat_params.json; AquaCrop-OSPy 3.1.2 reference library",
    )


_ANALOG_MAP: dict[str, str] = {
    "pearl_millet": "sorghum",
    "cluster_bean": "DryBean",
    "moth_bean": "DryBean",
    "mung_bean": "DryBean",
    "mustard": "Sunflower",
    "chickpea": "DryBean",
    "cumin": "DryBean",
    "groundnut": "Soybean",
    "sesame": "Sunflower",
    "castor": "Sunflower",
    "berseem": "Alfalfa",
    "sudan_grass": "Sorghum",
}

_WHEAT_TEMPLATE = _load_wheat()
_CROPS: dict[str, CropParams] = {"wheat": _WHEAT_TEMPLATE}

for _name, _analog in _ANALOG_MAP.items():
    _tmpl_params = dict(_WHEAT_TEMPLATE.parameters)
    _CROPS[_name] = CropParams(
        crop_id=_name,
        status="PLACEHOLDER",
        source="PLACEHOLDER",
        analog_crop=_analog,
        placeholder_params=sorted(_tmpl_params.keys()),
        parameters=_tmpl_params,
        confidence={k: 0.35 for k in _tmpl_params},
        citation=(
            f"Placeholder parameter template seeded from tests/golden/wheat_params.json; "
            f"intended analog_crop={_analog}. Requires local calibration."
        ),
    )


def get_crop(
    crop_id: str,
    variety: str | None = None,
    hierarchy: dict[str, dict[str, float]] | None = None,
    *,
    allow_placeholder: bool = False,
) -> CropParams:
    key = crop_id.lower().replace(" ", "_")
    if key not in _CROPS:
        raise KeyError(f"crop {crop_id!r} is not in the declared crop library")
    crop = _CROPS[key].model_copy(deep=True)
    crop.variety = variety
    crop.overrides_by_level = hierarchy or {}
    for level in ("GENERIC", "REGIONAL", "FARM", "PLOT"):
        overrides = crop.overrides_by_level.get(level, {})
        crop.parameters.update(overrides)
        for k in overrides:
            if k in crop.placeholder_params:
                crop.placeholder_params.remove(k)
    if crop.status == "PLACEHOLDER" and not allow_placeholder:
        raise MissingDataError(
            "Crop has placeholder parameters and cannot be simulated for production",
            context={"crop": key, "analog_crop": crop.analog_crop, "needs_calibration": True},
        )
    return crop


def list_crops(status: str | None = None) -> list[CropParams]:
    return [v.model_copy(deep=True) for v in _CROPS.values() if status is None or v.status == status]


def diff(params_a: CropParams, params_b: CropParams) -> dict[str, tuple[float | None, float | None]]:
    keys = set(params_a.parameters) | set(params_b.parameters)
    return {
        k: (params_a.parameters.get(k), params_b.parameters.get(k))
        for k in sorted(keys)
        if params_a.parameters.get(k) != params_b.parameters.get(k)
    }


def validate(params: CropParams) -> list[str]:
    issues = []
    p = params.parameters
    ccx = p.get("CCx")
    if ccx is not None and not 0 < ccx <= 1:
        issues.append("CCx must be in (0,1]")
    for top, low in (("p_up1", "p_lo1"), ("p_up2", "p_lo2"), ("p_up3", "p_lo3"), ("p_up4", "p_lo4")):
        upper, lower = p.get(top), p.get(low)
        if upper is not None and lower is not None and upper >= lower:
            issues.append(f"{top} must be less than {low}")
    return issues
