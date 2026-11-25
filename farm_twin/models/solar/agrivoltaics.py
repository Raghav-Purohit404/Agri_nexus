"""
FILE: farm_twin/models/solar/agrivoltaics.py
PURPOSE: Agrivoltaic inter-row pitch, beam transmission, crop shade response, and Land Equivalent Ratio.
"""

from __future__ import annotations

import math
from typing import Any


def min_inter_row_pitch_m(width_m: float, tilt_deg: float, sun_elev_deg: float) -> float:
    """Master Ref E11.8: P_min = W_c * (cos(beta) + sin(beta) / tan(alpha_s))."""
    if width_m <= 0 or sun_elev_deg <= 0:
        raise ValueError("width_m > 0 and sun_elev_deg > 0 required")
    beta = math.radians(tilt_deg)
    alpha = math.radians(sun_elev_deg)
    return width_m * (math.cos(beta) + math.sin(beta) / math.tan(alpha))


def beam_transmission(collector_width_m: float, pitch_m: float) -> float:
    """Fraction of ground receiving direct beam: tau_beam = 1 - w / P."""
    if pitch_m <= 0 or collector_width_m < 0:
        raise ValueError("pitch_m > 0 and collector_width_m >= 0 required")
    return max(0.0, min(1.0, 1.0 - collector_width_m / pitch_m))


def land_equivalent_ratio(relative_yield: float, pv_energy_kwh: float, ref_pv_energy_kwh: float) -> float:
    """LER = RY + E_AV / E_ref."""
    if ref_pv_energy_kwh <= 0:
        raise ValueError("ref_pv_energy_kwh must be positive")
    return relative_yield + pv_energy_kwh / ref_pv_energy_kwh


def agrivoltaic_strip_response(
    *,
    open_field_yield_t_ha: float,
    shade_exponent_beta: float,
    collector_width_m: float,
    pitch_m: float,
    pv_energy_kwh: float,
    ref_pv_energy_kwh: float,
) -> dict[str, Any]:
    """Compute agrivoltaic strip RY, shaded yield, LER, always flagged agrivoltaic_unvalidated."""
    tau = beam_transmission(collector_width_m, pitch_m)
    ry = tau**shade_exponent_beta
    ler = land_equivalent_ratio(ry, pv_energy_kwh, ref_pv_energy_kwh)
    return {
        "tau_beam": tau,
        "relative_yield": ry,
        "shaded_yield_t_ha": open_field_yield_t_ha * ry,
        "ler": ler,
        "quality_flag": "agrivoltaic_unvalidated",
    }
