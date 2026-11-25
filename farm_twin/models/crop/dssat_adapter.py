"""
FILE: farm_twin/models/crop/dssat_adapter.py
PURPOSE: OPTIONAL Level-3 cross-validation engine: run DSSAT-CSM (external executable, BSD-3)
as a subprocess and compare to Level 1. NEVER required for the core pipeline.
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class DSSATAvailability:
    available: bool
    executable: str | None
    reason: str


@dataclass(frozen=True)
class DSSATSummary:
    yield_t_ha: float
    biomass_t_ha: float
    seasonal_irrigation_mm: float
    maturity_doy: str | None = None


@dataclass(frozen=True)
class CrossCheckResult:
    l1_yield_t_ha: float
    dssat_yield_t_ha: float
    relative_diff: float
    disagreement_flag: bool
    auto_switched: bool = False
    note: str = ""


def locate_executable() -> DSSATAvailability:
    exe = os.environ.get("DSSAT_EXE") or shutil.which("dscsm048")
    if exe and Path(exe).exists():
        return DSSATAvailability(
            True, exe, "external DSSAT executable located; adapter format support is not yet validated"
        )
    return DSSATAvailability(False, None, "DSSAT executable unavailable; Level-3 integration not operational")


def write_inputs(
    workdir: str | Path,
    plot_state: dict[str, Any],
    weather: pd.DataFrame,
    crop_cfg: dict[str, Any],
    plan: dict[str, Any] | None = None,
) -> dict[str, Path]:
    """Write DSSAT-CSM .WTH, .SOL, FILEX (.WHX), and DSSBatch.v48 into workdir."""
    wd = Path(workdir)
    wd.mkdir(parents=True, exist_ok=True)
    site = str(plot_state.get("site_code", "JODH"))[:4].upper()

    # 1. Weather (.WTH)
    wth_path = wd / f"{site}2601.WTH"
    lines = [
        f"*WEATHER DATA : {site}",
        "@ INSI      LAT     LONG  ELEV   TAV   AMP REFHT WNDHT",
        f"  {site:<4}   {plot_state.get('lat_deg', 26.24):6.2f}   {plot_state.get('lon_deg', 73.02):6.2f}  "
        f"{plot_state.get('elev_m', 224.0):4.0f}  25.0  10.0   2.0   2.0",
        "@DATE  SRAD  TMAX  TMIN  RAIN",
    ]
    for _, row in weather.iterrows():
        dt = pd.to_datetime(row["date"])
        yyddd = f"{dt.year % 100:02d}{dt.timetuple().tm_yday:03d}"
        srad = float(row.get("rs_mj_m2", 18.0))
        tmax = float(row["tmax_c"])
        tmin = float(row["tmin_c"])
        rain = float(row.get("rain_mm", 0.0))
        lines.append(f"{yyddd} {srad:5.1f} {tmax:5.1f} {tmin:5.1f} {rain:5.1f}")
    wth_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. Soil (.SOL)
    sol_path = wd / f"{site}.SOL"
    sol_lines = [
        f"*SOILS: {site}",
        f"*{site}000001  GENERIC     SL   150  Pilot profile",
        "@SITE        COUNTRY          LAT     LONG SCS FAMILY",
        f" {site:<11} INDIA         {plot_state.get('lat_deg', 26.24):6.2f}   {plot_state.get('lon_deg', 73.02):6.2f}  SandyLoam",
        "@  SLB  SLMH  SLLL  SDUL  SSAT  SRGF  SSKS  SBDM  SLOC  SLCL  SLSI  SLPH",
        "    30    AP  0.10  0.22  0.41  1.00  5.00  1.45  0.50  10.0  20.0   7.8",
    ]
    sol_path.write_text("\n".join(sol_lines) + "\n", encoding="utf-8")

    # 3. Experiment (FILEX)
    exp_path = wd / f"{site}2601.WHX"
    crop_name = str(crop_cfg.get("crop_id", "WHEAT")).upper()[:2]
    exp_lines = [
        f"*EXP.DETAILS: {site}2601{crop_name} FARM_TWIN CROSS-CHECK",
        "*TREATMENTS                        -------------FACTOR LEVELS------------",
        "@N R O C TNAME.................... CU FL SA IC MP MI MF MR MC MT ME MH SM",
        " 1 1 0 0 BASELINE                   1  1  0  1  1  1  0  0  0  0  0  0  1",
        f"*SIMULATION_PLAN: {(plan or {}).get('name', 'default')}",
    ]
    exp_path.write_text("\n".join(exp_lines) + "\n", encoding="utf-8")

    # 4. Batch
    batch_path = wd / "DSSBatch.v48"
    batch_path.write_text(f"$BATCH(WHEAT)\n{exp_path.name}  1  1  0  0\n", encoding="utf-8")

    return {"weather": wth_path, "soil": sol_path, "experiment": exp_path, "batch": batch_path}


def parse_summary_out(summary_path: str | Path) -> DSSATSummary:
    """Parse DSSAT Summary.OUT (HWAM kg/ha -> t/ha, CWAM kg/ha -> t/ha, IRCM mm)."""
    text = Path(summary_path).read_text(encoding="utf-8")
    header_idx: int | None = None
    cols: list[str] = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("@"):
            cols = line.lstrip("@").split()
            header_idx = i
            break
    if header_idx is None:
        raise ValueError("Summary.OUT missing @ header line")
    for line in lines[header_idx + 1 :]:
        stripped = line.strip()
        if not stripped or stripped.startswith("*"):
            continue
        vals = stripped.split()
        row = dict(zip(cols, vals))
        hwam = float(row["HWAM"]) / 1000.0
        cwam = float(row.get("CWAM", 0.0)) / 1000.0
        ircm = float(row.get("IRCM", 0.0))
        return DSSATSummary(
            yield_t_ha=hwam,
            biomass_t_ha=cwam,
            seasonal_irrigation_mm=ircm,
            maturity_doy=row.get("MDAT"),
        )
    raise ValueError("Summary.OUT contains no data rows")


def cross_check_yield(l1_yield_t_ha: float, dssat_yield_t_ha: float, threshold: float = 0.25) -> CrossCheckResult:
    """Compare L1 and DSSAT yield; >25% disagreement flags without auto-switching."""
    denom = max(abs(dssat_yield_t_ha), 1e-6)
    rel = abs(l1_yield_t_ha - dssat_yield_t_ha) / denom
    flagged = rel > threshold
    note = "DISAGREEMENT_GT_25PCT_FLAGGED_NO_AUTOSWITCH" if flagged else "WITHIN_AGREEMENT_BAND"
    return CrossCheckResult(
        l1_yield_t_ha=l1_yield_t_ha,
        dssat_yield_t_ha=dssat_yield_t_ha,
        relative_diff=rel,
        disagreement_flag=flagged,
        auto_switched=False,
        note=note,
    )


def run(*args: object, **kwargs: object) -> None:
    status = locate_executable()
    if not status.available:
        raise RuntimeError(status.reason)
    raise NotImplementedError("DSSAT subprocess execution requires local binary installation")
