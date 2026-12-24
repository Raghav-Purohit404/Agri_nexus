"""
FILE: farm_twin/models/crop/transpiration_biomass_hi.py
PURPOSE: Transpiration demand/actual, biomass accumulation, harvest index and yield.

1. TRANSPIRATION
   Potential transpiration TrPot = Kcb * CC* * ET0, where CC* = 1.72*CC - CC^2 + 0.3*CC^3 capped at 1 (adjusts cover to transpiring area). Optional crop-ageing decline of Kcb after senescence onset by `fage` %/day (default off; enable only if golden tests demand it).
   (Aging: Kcb declines late season by `fage` (crop file; default 0.3 %/day) after senescence onset: Kcb_eff = Kcb - (t - t_age_start)*(fage/100)*CC^? ... keep optional, default off, validate on golden.)
   TrAct = TrPot * Ks_sto (and * Ks_aer if aeration stress; * (1 - salinity if config pathway 'transpiration')). Extraction: distribute TrAct over root layers with a root-sink profile (S_i proportional to exp-shaped root density, e.g. SxTop=0.048,SxBot=0.012 m3/m3/day maxima, linearly interpolated with depth; per-layer actual limited by water above theta_wp + stress). Keep the 'max extraction per layer' logic and the redistribution of unmet demand to wetter layers (upwards/downwards) - needed for mass balance + realistic stress onset.
2. BIOMASS (daily)  [VERIFIED structure]
   dB = WP_adj * (Tr / ET0) * Ks_temp_bio * f_co2 * Ks_sal * Ks_N * Ks_PK       [t/ha/day when WP in t/ha and Tr/ET0 in mm/mm; WP stored normalised in g/m2 -> 10 g/m2 = 0.1 t/ha: convert once at boundary]
   WP_adj (water productivity adjusted for crop type and growth stage): CropType 1 (leafy) and 2 (root/tuber) and 3 (fruit/grain): during yield formation after HIstart for type 3, WP is reduced by WPy % (crop param, e.g. 100 -> no reduction) : WP_adj = WP * (1 - (1 - WPy/100) * fswitch) with fswitch = fraction of yield-formation period elapsed (0..1) ; ET0-normalised WP* ; WP is in g biomass per m2 per mm Tr/ET0-normalised, CO2-adjusted as WP(CO2) = WP * (CO2_ref... ) -> Level 1: f_co2 = 1.0 (configurable table `co2_ppm -> fCO2`),
   Biomass is capped: B_total_cum accumulates only while crop alive; with cold stress on dB: dB *= Ks_temp where temperature stress on biomass uses GDD_lo/GDD_up thresholds.
   Carry `B_nostress` in parallel (dB with all Ks = 1 and CC no-stress) for the stress report and for HI pre-flowering factor.
   SHADE / LIGHT LIMITATION (NEW - agrivoltaics; see models/agrivoltaic/crop_coupling.py): dB = min(dB_water, RUE * fPAR * PAR_ground_MJ) when `light_limited=True`; RUE crop parameter in g DM per MJ intercepted PAR (calibratable; placeholder priors per crop, flagged); fPAR = CC_effective (cover proxy), Level 1.
3. HARVEST INDEX
   Reference HI build-up, logistic [VERIFIED form] from start of yield formation (t = days since HIstart, adjusted):
        HIref(t) = HIini*HI0 / (HIini + (HI0 - HIini)*exp(-HIGC*t)),  HIini = 0.01
        HIGC found by search: smallest HIGC (step 0.001) such that HIref(YldFormCD) > 0.98*HI0 (if HIest >= HI0 subtract one step)
        Linear tail: tLinSwitch/dHILinear computed by scanning ti = 1..YldFormCD for the first ti where HIest = HI(ti) + (YldFormCD-ti)*(HI(ti)-HI(ti-1)) > HI0; switch at ti-1; dHILinear = (HI0 - HI(tSwitch))/(YldFormCD - tSwitch). After tLinSwitch HI grows linearly (applies to root/tuber; for grain-type crops keep logistic).
        Root/tuber crops (CropType 2) and fruit (3) may have pre-yield HI offset by `dHI0` bound.
   Adjustments (multiplicative on HIref): HI_adj = HIref * f_pre * f_post * f_pol, bounded to [0, HI0*(1 + dHI0/100)]. Components:
        f_pre : effect of water stress before flowering. Compute from biomass ratio B/B_nostress at start of flowering and from the stress counters of canopy expansion & stomata:
                reduction when canopy growth stress is moderate can INCREASE HI for some crops (a_HI positive: 'HI increase from pre-flowering stress', crop param `a_HI`) but stomatal closure stress before flowering decreases it by `b_HI`. Use crop params a_HI, b_HI, dHI_pre.
        f_post: effect of stress during yield formation: canopy-senescence stress, stomatal-closure stress (b_HI-like params) bounded by dHI0 and a 'HIini freeze' when canopy collapses.
        f_pol : pollination: fraction of flowers pollinated = clip(1 - heat/cold/water pollination failure, 0,1) (accumulated over flowering days, weighted by flowering duration); f_pol multiplies HI and persists.
   Yield(t) = B(t) * HI_adj(t) * (1/100 factor for unit) ; Final dry yield at maturity; fresh yield = dry / (1 - FC) with FC water-content fraction of the harvested product (crop file: e.g. grain 0.12 -> fresh = dry/(1-0.12)); report BOTH, always labelled.
   NOTE: the hard-to-copy details above (a_HI, b_HI exact stress formulas) must be implemented so that the GOLDEN fixtures (Tunis wheat, 6 seasons rainfed & irrigated) reproduce yields within +/-3 % and seasonal irrigation within +/-5 mm; failing golden tests block promotion of this module.
TESTS: HIGC search gives value for wheat (HI0=0.48, YldFormCD per library); HIref(YldFormCD)=0.98*HI0 +/- 0.01; dB scales linearly with Tr/ET0; mass accounting B(t) cumulative.
"""

from __future__ import annotations

import math


def aged_crop_coefficient(
    kcb: float, fage_pct: float, age_days: float, peak_cover: float,
    co2_ppm: float | None = None, reference_ppm: float = 369.41,
) -> float:
    """Adjust the basal coefficient for canopy age and atmospheric CO2."""
    coefficient = max(0.0, kcb - max(0.0, age_days - 5) * fage_pct / 100 * peak_cover)
    if co2_ppm is not None and co2_ppm > reference_ppm:
        coefficient *= max(0.0, 1 - 0.05 * (co2_ppm - reference_ppm) / (550 - reference_ppm))
    return coefficient


def transpiration_potential(
    kcb: float, canopy_cover: float, et0_mm: float, ks_temp: float = 1.0, *,
    peak_cover: float | None = None, decline_exponent: float = 1.0,
) -> float:
    cc = min(1.0, max(0.0, canopy_cover))
    cc_star = min(1.0, 1.72 * cc - cc**2 + 0.3 * cc**3)
    decline = (cc / peak_cover) ** decline_exponent if peak_cover is not None and 0 < cc < peak_cover else 1.0
    return max(0.0, kcb * cc_star * et0_mm * min(1.0, max(0.0, ks_temp)) * decline)


def transpiration_actual(
    tr_pot_mm: float, ks_sto: float, ks_aer: float = 1.0, salinity_pathway: str = "biomass", ks_sal: float = 1.0
) -> float:
    sal = ks_sal if salinity_pathway == "transpiration" else 1.0
    return max(0.0, tr_pot_mm * min(1, max(0, ks_sto)) * min(1, max(0, ks_aer)) * sal)


def biomass_increment(
    wp_g_m2: float,
    tr_mm: float,
    et0_mm: float,
    *,
    ks_temp: float = 1,
    f_co2: float = 1,
    ks_sal: float = 1,
    ks_n: float = 1,
    ks_pk: float = 1,
    rue_g_mj: float | None = None,
    fpar: float | None = None,
    par_mj_m2: float | None = None,
    crop_type: int = 1,
    hi_t: float = 0.0,
    yld_form_days: int = 0,
    wpy_pct: float = 100.0,
    determinant: bool = True,
    linear_switch: float = 0.0,
) -> float:
    if et0_mm <= 0:
        return 0.0
    # 1 g/m2 equals 0.01 t/ha.
    wp_adjusted = wp_g_m2
    if crop_type == 3 and hi_t > 0 and yld_form_days > 0:
        fswitch = min(1.0, max(0.0, hi_t / linear_switch)) if determinant and linear_switch > 0 else 1.0
        wp_adjusted *= 1.0 - (1.0 - wpy_pct / 100.0) * fswitch
    water_driven_t_ha = wp_adjusted * 0.01 * (tr_mm / et0_mm) * ks_temp * f_co2 * ks_sal * ks_n * ks_pk
    if rue_g_mj is not None and fpar is not None and par_mj_m2 is not None:
        light_limited_t_ha = rue_g_mj * fpar * par_mj_m2 * 0.01
        return max(0.0, min(water_driven_t_ha, light_limited_t_ha))
    return max(0.0, water_driven_t_ha)


def co2_productivity_factor(
    co2_ppm: float,
    *,
    wp_g_m2: float,
    reference_ppm: float = 369.41,
    bsted: float = 0.000138,
    bface: float = 0.001165,
    fsink: float = 0.5,
) -> float:
    """AquaCrop water-productivity adjustment for atmospheric CO2."""
    if co2_ppm <= 0 or reference_ppm <= 0 or wp_g_m2 < 0 or not 0 <= fsink <= 1:
        raise ValueError("invalid CO2 or crop productivity parameters")
    fw = 0.0 if co2_ppm <= reference_ppm else min(1.0, (co2_ppm - reference_ppm) / (550 - reference_ppm))
    old_factor = (co2_ppm / reference_ppm) / (
        1.0
        + (co2_ppm - reference_ppm)
        * ((1.0 - fw) * bsted + fw * (bsted * fsink + bface * (1.0 - fsink)))
    )
    if co2_ppm <= reference_ppm:
        raw_factor = old_factor
    else:
        shape = -4.61824 - 3.43831 * fsink - 5.32587 * fsink**2
        if co2_ppm >= 2000:
            new_factor = 1.58
        else:
            relative = (co2_ppm - reference_ppm) / (2000 - reference_ppm)
            new_factor = 1.0 + 0.58 * (math.exp(relative * shape) - 1.0) / (math.exp(shape) - 1.0)
        raw_factor = old_factor if co2_ppm <= 550 and old_factor < new_factor else new_factor
    crop_type_factor = 0.0 if wp_g_m2 >= 40 else 1.0 if wp_g_m2 <= 20 else (40 - wp_g_m2) / 20
    return 1.0 + crop_type_factor * (raw_factor - 1.0)


def find_higc(hi0: float, yld_form_days: int, hi_ini: float = 0.01) -> float:
    if not 0 < hi_ini < hi0 <= 1 or yld_form_days <= 0:
        raise ValueError("invalid harvest-index parameters")
    higc = 0.001
    end = 0.0
    while end <= 0.98 * hi0 and higc < 100:
        higc += 0.001
        end = hi_ini * hi0 / (hi_ini + (hi0 - hi_ini) * math.exp(-higc * yld_form_days))
    if end >= hi0:
        higc -= 0.001
    return higc


def harvest_index_reference(
    t: float,
    hi0: float,
    higc: float,
    hi_ini: float = 0.01,
    *,
    crop_type: int = 1,
    linear_switch: float = 0.0,
    linear_rate: float = 0.0,
) -> float:
    if t <= 0:
        return 0.0
    logistic_t = min(t, linear_switch) if crop_type == 3 and linear_switch > 0 else t
    hi = hi_ini * hi0 / (hi_ini + (hi0 - hi_ini) * math.exp(-higc * logistic_t))
    if crop_type == 3 and linear_switch > 0 and t >= linear_switch:
        hi += linear_rate * (t - linear_switch)
    if hi >= 0.9799 * hi0:
        return hi0
    if hi <= hi_ini + 0.004:
        return 0.0
    return min(hi0, hi)


def find_hi_linear(hi0: float, yld_form_days: int, higc: float, hi_ini: float = 0.01) -> tuple[int, float]:
    """Return AquaCrop's grain HI logistic-to-linear switch and slope."""
    ti = 0
    estimate = 0.0
    previous = hi_ini
    while estimate <= hi0 and ti < yld_form_days:
        ti += 1
        current = hi_ini * hi0 / (hi_ini + (hi0 - hi_ini) * math.exp(-higc * ti))
        estimate = current + (yld_form_days - ti) * (current - previous)
        previous = current
    switch = ti - 1
    at_switch = (
        hi_ini * hi0 / (hi_ini + (hi0 - hi_ini) * math.exp(-higc * switch)) if switch > 0 else 0.0
    )
    return switch, (hi0 - at_switch) / (yld_form_days - switch)


def yield_t_ha(biomass_t_ha: float, hi_adjusted: float, fc_fraction: float = 0.12) -> tuple[float, float]:
    dry = max(0, biomass_t_ha * min(1, max(0, hi_adjusted)))
    return dry, dry / max(1e-12, 1 - fc_fraction)
