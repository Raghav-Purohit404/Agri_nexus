"""
FILE: farm_twin/models/hydraulics/drip.py
PURPOSE: Drip/pressurized irrigation hydraulics: emitter q=k*h^x, Hazen-Williams pipe friction,
pump power & specific energy, emission/Christiansen uniformity, power windows, and dual-Kc wetting.
"""

from __future__ import annotations

import math
from typing import Sequence

RHO_WATER = 1000.0  # kg/m3
GRAVITY = 9.81  # m/s2


def emitter_discharge_lph(k: float, head_m: float, x: float = 0.5) -> float:
    """Emitter flow rate q = k * h^x (L/h); x=0.5 turbulent, x=0 pressure-compensating."""
    if k <= 0 or head_m < 0 or x < 0:
        raise ValueError("k > 0, head_m >= 0, x >= 0 required")
    return k * math.pow(head_m, x)


def hazen_williams_head_loss_m(
    length_m: float,
    flow_m3_h: float,
    diameter_mm: float,
    c_factor: float = 150.0,
) -> float:
    """Hazen-Williams friction head loss (m): h_f = 10.67 * L * Q^1.852 / (C^1.852 * D^4.871)."""
    if length_m < 0 or flow_m3_h < 0 or diameter_mm <= 0 or c_factor <= 0:
        raise ValueError("invalid Hazen-Williams inputs")
    q_m3_s = flow_m3_h / 3600.0
    d_m = diameter_mm / 1000.0
    return 10.67 * length_m * math.pow(q_m3_s, 1.852) / (math.pow(c_factor, 1.852) * math.pow(d_m, 4.871))


def pump_power_kw(
    flow_m3_h: float,
    head_m: float,
    efficiency: float,
    rho: float = RHO_WATER,
    g: float = GRAVITY,
) -> float:
    """Shaft/input pump power P_kW = rho * g * Q * H / (1000 * eta)."""
    if flow_m3_h < 0 or head_m < 0 or not 0 < efficiency <= 1:
        raise ValueError("flow >= 0, head >= 0, efficiency in (0, 1] required")
    q_m3_s = flow_m3_h / 3600.0
    return (rho * g * q_m3_s * head_m) / (1000.0 * efficiency)


def energy_kwh_per_m3(head_m: float, efficiency: float, rho: float = RHO_WATER, g: float = GRAVITY) -> float:
    """Specific pumping energy (kWh/m3)."""
    if head_m < 0 or not 0 < efficiency <= 1:
        raise ValueError("head >= 0, efficiency in (0, 1] required")
    return (rho * g * head_m) / (3_600_000.0 * efficiency)


def emission_uniformity(emitter_flows_lph: Sequence[float], cv: float = 0.05, emitters_per_plant: int = 1) -> float:
    """Keller & Karmeli Emission Uniformity (%): EU = 100 * (1 - 1.27*CV/sqrt(n)) * (q_min / q_avg)."""
    if not emitter_flows_lph or emitters_per_plant < 1:
        raise ValueError("non-empty emitter flows and emitters_per_plant >= 1 required")
    q_avg = sum(emitter_flows_lph) / len(emitter_flows_lph)
    q_min = min(emitter_flows_lph)
    if q_avg <= 0:
        return 0.0
    return max(0.0, min(100.0, 100.0 * (1.0 - 1.27 * cv / math.sqrt(emitters_per_plant)) * (q_min / q_avg)))


def christiansen_uniformity(depths_or_flows: Sequence[float]) -> float:
    """Christiansen Uniformity (%): CU = 100 * (1 - sum(|x_i - mean|) / (N * mean))."""
    if not depths_or_flows:
        raise ValueError("non-empty sequence required")
    mean_v = sum(depths_or_flows) / len(depths_or_flows)
    if mean_v <= 0:
        return 0.0
    mad = sum(abs(x - mean_v) for x in depths_or_flows)
    return max(0.0, min(100.0, 100.0 * (1.0 - mad / (len(depths_or_flows) * mean_v))))


def schedule_within_power_windows(
    demand_m3: float,
    flow_m3_h: float,
    windows: Sequence[tuple[float, float]],
) -> tuple[float, float]:
    """Return (delivered_m3, unserved_m3) constrained by available power windows [(start_h, end_h), ...]."""
    total_hours = sum(max(0.0, end - start) for start, end in windows)
    capacity_m3 = total_hours * max(0.0, flow_m3_h)
    delivered = min(max(0.0, demand_m3), capacity_m3)
    return delivered, max(0.0, demand_m3 - delivered)


def dual_kc_wetting_factor(wetted_fraction: float, canopy_cover: float) -> float:
    """FAO-56 dual-Kc exposed & wetted soil fraction f_ew = min(1 - fc, fw)."""
    fw = max(0.01, min(1.0, wetted_fraction))
    fc = max(0.0, min(1.0, canopy_cover))
    return min(1.0 - fc, fw)
