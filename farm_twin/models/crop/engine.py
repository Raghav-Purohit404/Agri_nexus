"""Stable adapter around the pinned AquaCrop-OSPy reference simulator.

The native implementation remains available for explicitly experimental use;
this module is the primary Level-1 crop-engine seam (D8).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from typing import Any, Mapping, Protocol, Sequence
import importlib.metadata

import pandas as pd

from farm_twin.models.soil.water_balance import WaterColumn


@dataclass(frozen=True)
class CropEngineResult:
    daily: list[dict[str, Any]]
    seasons: list[dict[str, Any]]
    engine_id: str
    simulator_version: str
    provenance: dict[str, Any]
    must_show: list[str]


class CropEngine(Protocol):
    """Common boundary for primary and explicitly experimental L1 crop engines."""

    def run_season(
        self,
        weather: pd.DataFrame,
        crop_parameters: dict[str, Any],
        initial_water: WaterColumn,
        planting_date: date,
        *,
        irrigation_policy: dict[str, Any] | None = None,
        area_m2: float = 1.0,
        simulation_start_date: date | None = None,
        simulation_end_date: date | None = None,
        param_draws: Sequence[Mapping[str, Any]] | None = None,
    ) -> CropEngineResult: ...


class AquaCropOSPyEngine:
    """Run crop and water dynamics with the pinned AquaCrop-OSPy reference package."""

    engine_id = "aquacrop_ospy"
    required_version = "3.1.2"

    def run_season(
        self,
        weather: pd.DataFrame,
        crop_parameters: dict[str, Any],
        initial_water: WaterColumn,
        planting_date: date,
        *,
        irrigation_policy: dict[str, Any] | None = None,
        area_m2: float = 1.0,
        simulation_start_date: date | None = None,
        simulation_end_date: date | None = None,
        param_draws: Sequence[Mapping[str, Any]] | None = None,
    ) -> CropEngineResult:
        if param_draws is not None:
            if not param_draws:
                raise ValueError("param_draws must contain at least one parameter set")
            draw_results = [
                self.run_season(
                    weather,
                    {**crop_parameters, **draw},
                    initial_water,
                    planting_date,
                    irrigation_policy=irrigation_policy,
                    area_m2=area_m2,
                    simulation_start_date=simulation_start_date,
                    simulation_end_date=simulation_end_date,
                )
                for draw in param_draws
            ]
            draw_daily = [
                {**row, "parameter_draw_index": index}
                for index, result in enumerate(draw_results)
                for row in result.daily
            ]
            seasons = [
                {**row, "parameter_draw_index": index}
                for index, result in enumerate(draw_results)
                for row in result.seasons
            ]
            return CropEngineResult(
                daily=draw_daily,
                seasons=seasons,
                engine_id=self.engine_id,
                simulator_version=self.required_version,
                provenance={"draw_count": len(draw_results), "draws": [result.provenance for result in draw_results]},
                must_show=sorted({warning for result in draw_results for warning in result.must_show}),
            )
        del area_m2  # AquaCrop reports area-normalized yields in t/ha.
        version = importlib.metadata.version("aquacrop")
        if version != self.required_version:
            raise RuntimeError(f"D8 requires aquacrop=={self.required_version}; found {version}")
        from aquacrop import AquaCropModel, Crop, InitialWaterContent, IrrigationManagement, Soil

        policy = irrigation_policy or {"mode": "RAINFED"}
        mode = str(policy.get("mode", "RAINFED")).upper()
        if mode == "RAINFED":
            irrigation = IrrigationManagement(irrigation_method=0)
        elif mode in {"SOIL_MOISTURE_THRESHOLD", "SMT"}:
            smt = policy.get("smt_pct_taw", 70.0)
            thresholds = [float(value) for value in smt] if isinstance(smt, (list, tuple)) else [float(smt)] * 4
            if len(thresholds) != 4 or any(not 0 <= value <= 100 for value in thresholds):
                raise ValueError("SMT irrigation requires four thresholds in [0, 100] percent")
            irrigation = IrrigationManagement(irrigation_method=1, SMT=thresholds)
        else:
            raise ValueError(f"unsupported AquaCrop irrigation mode: {mode}")

        required_weather = {"date", "tmin_c", "tmax_c", "rain_mm", "et0_mm"}
        if not required_weather.issubset(weather.columns):
            raise ValueError(f"weather requires columns {sorted(required_weather)}")
        forcing = weather.loc[:, ["date", "tmin_c", "tmax_c", "rain_mm", "et0_mm"]].copy()
        forcing["Date"] = pd.to_datetime(forcing.pop("date"))
        forcing = forcing.rename(columns={
            "tmin_c": "MinTemp", "tmax_c": "MaxTemp", "rain_mm": "Precipitation", "et0_mm": "ReferenceET",
        }).sort_values("Date").reset_index(drop=True)
        dates = forcing["Date"].dt.date.to_list()
        if not dates or dates[0] > (simulation_start_date or planting_date):
            raise ValueError("weather must begin on or before simulation start")
        if any((right - left).days != 1 for left, right in zip(dates, dates[1:])):
            raise ValueError("weather must be daily and contiguous")
        start_date = simulation_start_date or planting_date
        end_date = simulation_end_date or dates[-1]
        if start_date > end_date:
            raise ValueError("simulation start must not exceed simulation end")
        if end_date > dates[-1]:
            raise ValueError("weather does not cover the requested simulation end")
        if not start_date <= planting_date <= end_date:
            raise ValueError("planting date must fall within the simulation period")

        layers = sorted(initial_water.layers, key=lambda layer: layer.top_m)
        if not layers or abs(layers[0].top_m) > 1e-9:
            raise ValueError("soil profile must start at 0 m and include hydraulic layers")
        for previous, current in zip(layers, layers[1:]):
            if abs(previous.bottom_m - current.top_m) > 1e-9:
                raise ValueError("soil hydraulic layers must be contiguous")
        depths = [float(layer.bottom_m - layer.top_m) for layer in layers]
        hydraulic_profiles = {
            (float(layer.theta_wp), float(layer.theta_fc), float(layer.theta_sat), float(layer.ksat_mm_day))
            for layer in layers
        }
        common_profile = len(hydraulic_profiles) == 1
        hydraulic = next(iter(hydraulic_profiles))
        reference_soils = {
            (0.10, 0.22, 0.41, 1200.0): "SandyLoam",
            (0.15, 0.31, 0.46, 500.0): "Loam",
            (0.08, 0.16, 0.38, 2200.0): "LoamySand",
        }
        soil_type = reference_soils.get(hydraulic, "custom") if common_profile else "custom"
        soil = Soil(
            soil_type, dz=depths, rew=float(initial_water.rew_mm if initial_water.rew_mm is not None else 9.0),
            cn=float(policy.get("curve_number", 61.0)),
        )
        if soil_type == "custom":
            profile_groups: list[tuple[tuple[float, float, float, float], float]] = []
            for layer in layers:
                hydraulic_layer = (float(layer.theta_wp), float(layer.theta_fc), float(layer.theta_sat), float(layer.ksat_mm_day))
                if profile_groups and profile_groups[-1][0] == hydraulic_layer:
                    profile_groups[-1] = (hydraulic_layer, float(layer.bottom_m))
                else:
                    profile_groups.append((hydraulic_layer, float(layer.bottom_m)))
            for hydraulic_layer, bottom_m in profile_groups:
                soil.add_layer(bottom_m, *hydraulic_layer, 100.0)
        if all(abs(layer.theta - layers[0].theta) < 1e-12 for layer in layers):
            init_depths, init_values = [float(layers[-1].bottom_m)], [float(layers[0].theta)]
        else:
            init_depths = [float(layer.bottom_m) for layer in layers]
            init_values = [float(layer.theta) for layer in layers]
        initial = InitialWaterContent("Num", method="Depth", depth_layer=init_depths, value=init_values)
        crop_name_value = crop_parameters.get("Name")
        if crop_name_value is None:
            crop_id = str(crop_parameters.get("crop_id", "wheat")).lower()
            if crop_id not in {"wheat", "wheatgdd"}:
                raise ValueError(f"no verified AquaCrop reference mapping exists for crop_id={crop_id!r}")
            crop_name_value = "Wheat"
        crop_name = str(crop_name_value)
        crop_kwargs = {
            key: value for key, value in crop_parameters.items()
            if key not in {"Name", "crop_id"} and isinstance(value, (int, float)) and value != -9
        }
        crop = Crop(crop_name, planting_date.strftime("%m/%d"), **crop_kwargs)
        model = AquaCropModel(
            sim_start_time=(simulation_start_date or planting_date).strftime("%Y/%m/%d"),
            sim_end_time=(simulation_end_date or dates[-1]).strftime("%Y/%m/%d"),
            weather_df=forcing,
            soil=soil,
            crop=crop,
            initial_water_content=initial,
            irrigation_management=irrigation,
        )
        model.run_model(till_termination=True)
        outputs = model._outputs
        growth = outputs.crop_growth.copy()
        water = outputs.water_flux.copy()
        if len(growth) != len(water):
            raise RuntimeError("AquaCrop-OSPy daily output tables have different row counts")
        daily_frame = growth.reset_index(drop=True).join(
            water.reset_index(drop=True).drop(columns=["time_step_counter", "season_counter", "dap"], errors="ignore")
        )
        start = simulation_start_date or planting_date
        et0_by_date = dict(zip(forcing["Date"].dt.date, forcing["ReferenceET"], strict=True))
        daily: list[dict[str, Any]] = []
        for row_index, row in enumerate(daily_frame.to_dict(orient="records")):
            day = start + timedelta(days=row_index)
            daily.append({
                "date": day.isoformat(), "dap": int(row["dap"]), "season": int(row["season_counter"]),
                "cc": float(row["canopy_cover"]), "biomass_t_ha": float(row["biomass"]),
                "hi": float(row["harvest_index_adj"]), "yield_t_ha": float(row["DryYield"]),
                "irrigation_mm": float(row["IrrDay"]), "transpiration_mm": float(row["Tr"]),
                "et0_mm": float(et0_by_date[day]),
            })
        seasons = []
        for row in outputs.final_stats.to_dict(orient="records"):
            seasons.append({
                "season": int(row["Season"]), "crop": str(row["crop Type"]),
                "harvest_date": str(row["Harvest Date (YYYY/MM/DD)"]),
                "dry_yield_t_ha": float(row["Dry yield (tonne/ha)"]),
                "fresh_yield_t_ha": float(row["Fresh yield (tonne/ha)"]),
                "seasonal_irrigation_mm": float(row["Seasonal irrigation (mm)"]),
            })
        package_root = Path(str(importlib.metadata.distribution("aquacrop").locate_file("aquacrop")))
        simulator_digest = sha256()
        for source_path in sorted(path for path in package_root.rglob("*") if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"):
            simulator_digest.update(source_path.relative_to(package_root).as_posix().encode())
            simulator_digest.update(source_path.read_bytes())
        simulator_hash = simulator_digest.hexdigest()
        try:
            code_commit = subprocess.run(
                ["git", "rev-parse", "HEAD"], capture_output=True, check=True, text=True, timeout=2,
            ).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            code_commit = None
        input_payload = {
            "weather": forcing.to_dict(orient="records"), "crop_parameters": crop_kwargs,
            "soil": [layer.model_dump(mode="json") for layer in layers],
            "rew_mm": initial_water.rew_mm, "initial_water": [layer.theta for layer in layers],
            "planting_date": planting_date.isoformat(),
            "irrigation_policy": policy,
            "simulation_start_date": (simulation_start_date or planting_date).isoformat(),
            "simulation_end_date": (simulation_end_date or dates[-1]).isoformat(),
        }
        data_hash = sha256(json.dumps(input_payload, sort_keys=True, default=str, separators=(",", ":")).encode()).hexdigest()
        predicted_value_provenance = {
            "source": "MODEL_PREDICTED", "data_hash": data_hash,
            "simulator_version": version, "simulator_hash": simulator_hash,
        }
        for value in daily:
            value["provenance"] = predicted_value_provenance
        for value in seasons:
            value["provenance"] = predicted_value_provenance
        return CropEngineResult(
            daily=daily, seasons=seasons, engine_id=self.engine_id, simulator_version=version,
            provenance={"data_hash": data_hash, "code_commit": code_commit, "simulator_version": version,
                        "simulator_hash": simulator_hash, "prior_hash": None, "seeds": [],
                        "needs_verification": ["code_commit"] if code_commit is None else []},
            must_show=["AquaCrop-OSPy reference-matched; not field-validated"],
        )


def get_primary_crop_engine() -> CropEngine:
    """Return the D8 primary reference engine; use native only by explicit selection."""
    return AquaCropOSPyEngine()
