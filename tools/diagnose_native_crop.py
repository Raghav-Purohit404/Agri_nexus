"""Compare native and pinned reference daily outputs on the Tunis wheat fixture."""
from datetime import date
import json
from pathlib import Path
import sys

import pandas as pd

from farm_twin.models.crop.aquacrop_native import run_season
from farm_twin.models.crop.engine import AquaCropOSPyEngine
from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "tests" / "golden"
    weather = pd.read_csv(root / "tunis_climate.csv").rename(columns={
        "Date": "date", "MinTemp": "tmin_c", "MaxTemp": "tmax_c",
        "Precipitation": "rain_mm", "ReferenceET": "et0_mm",
    })
    year = int(sys.argv[sys.argv.index("--year") + 1]) if "--year" in sys.argv else 1979
    start, planting, end = date(year, 10, 1), date(year, 10, 15), date(year + 1, 5, 31)
    dates = pd.to_datetime(weather["date"]).dt.date
    weather = weather[(dates >= start) & (dates <= end)]
    raw = json.loads((root / "wheat_params.json").read_text(encoding="utf-8"))
    params = {k: None if v == -9 else v for k, v in raw.items() if isinstance(v, (int, float))}
    params["CO2ppm"] = json.loads((root / "noaa_mauna_loa_co2_annual.json").read_text(encoding="utf-8"))["values"][str(year)]
    soil = WaterColumn(rew_mm=7, layers=[WaterLayer(
        top_m=i * 0.2, bottom_m=(i + 1) * 0.2, theta=0.22, theta_dry=0.05,
        theta_wp=0.10, theta_fc=0.22, theta_sat=0.41, ksat_mm_day=1200,
        tau=min(1.0, round(0.0866 * 1200**0.35, 2)),
    ) for i in range(10)])
    policy = {"mode": "SOIL_MOISTURE_THRESHOLD" if "--smt" in sys.argv else "RAINFED", "curve_number": 46.0}
    native = run_season(weather, params, soil, planting, irrigation_policy=policy)
    reference = AquaCropOSPyEngine().run_season(weather, params, soil, planting, irrigation_policy=policy,
                                               simulation_start_date=start, simulation_end_date=end)
    reference_zones = {}
    reference_fluxes = {}
    if "--soil" in sys.argv:
        from aquacrop import AquaCropModel, Crop, InitialWaterContent, IrrigationManagement, Soil
        import importlib
        from aquacrop.solution.root_zone_water import root_zone_water

        timestep = importlib.import_module("aquacrop.timestep.run_single_timestep")
        original_irrigation = timestep.irrigation

        def trace_irrigation(*args):
            result = original_irrigation(*args)
            dap = args[14]
            if "--compare" in sys.argv and dap > 0:
                zone = root_zone_water(args[17], args[12], args[13], args[18], args[16].Zmin, args[16].Aer)
                reference_zones[dap] = (float(zone[2]), float(zone[4]))
            if "--trace" in sys.argv and (1 <= dap <= 10 or result[3] > 0 or "--late" in sys.argv and 150 <= dap <= 180):
                zone = root_zone_water(args[17], args[12], args[13], args[18], args[16].Zmin, args[16].Aer)
                if dap == 1:
                    print(f"REF soil dz {args[17].dz[:3]} sum {args[17].dzsum[:3]} fc {args[17].th_fc[:3]} "
                          f"wp {args[17].th_wp[:3]} tau {args[17].tau[:3]} zmin {args[16].Zmin} zone {zone[:5]}")
                print(f"REF DAP {dap} zr {args[12]:.3f} dr/taw {zone[2]:.2f}/{zone[4]:.2f} "
                      f"ep/tp {args[10]:.2f}/{args[11]:.2f} rain {args[20]:.2f} irr {result[3]:.2f}")
            return result

        timestep.irrigation = trace_irrigation

        forcing = weather.rename(columns={"date": "Date", "tmin_c": "MinTemp", "tmax_c": "MaxTemp",
                                          "rain_mm": "Precipitation", "et0_mm": "ReferenceET"}).copy()
        forcing["Date"] = pd.to_datetime(forcing["Date"])
        crop = Crop("Wheat", "10/15", **{k: v for k, v in params.items() if v is not None})
        model = AquaCropModel(sim_start_time=start.strftime("%Y/%m/%d"), sim_end_time=end.strftime("%Y/%m/%d"), weather_df=forcing,
                              soil=Soil("SandyLoam", dz=[0.2] * 10, rew=7, cn=46), crop=crop,
                              initial_water_content=InitialWaterContent("Num", method="Depth", depth_layer=[2], value=[0.22]),
                              irrigation_management=IrrigationManagement(irrigation_method=1 if "--smt" in sys.argv else 0,
                                                                      SMT=[70] * 4))
        model.run_model(till_termination=True)
        reference_fluxes = {start + pd.Timedelta(days=int(r["time_step_counter"])): r
                            for r in model._outputs.water_flux.to_dict(orient="records")}
        timestep.irrigation = original_irrigation
        print(model._outputs.water_flux.head(24).to_string(index=False))
        print(model._outputs.water_storage.iloc[:24, :5].to_string(index=False))
    ref = {r["date"]: r for r in reference.daily}
    for row in native.daily:
        if "--compare" in sys.argv and 85 <= row["dap"] <= 100 and row["dap"] in reference_zones:
            flux = reference_fluxes.get(row["date"], {})
            print(f"ZONE DAP {row['dap']} native {row['dr_mm']:.2f} reference {reference_zones[row['dap']][0]:.2f} "
                  f"rain {float(weather.loc[pd.to_datetime(weather['date']).dt.date == row['date'], 'rain_mm'].iloc[0]):.2f} "
                  f"deep {row['deep_perc_mm']:.2f}/{flux.get('DeepPerc', 0):.2f} "
                  f"es {row['es_mm']:.2f}/{flux.get('Es', 0):.2f} runoff {row['runoff_mm']:.2f}/{flux.get('Runoff', 0):.2f}")
        if "--compare" in sys.argv and row["dap"] in reference_zones and row["zr_m"] >= 1.49:
            dr, taw = reference_zones[row["dap"]]
            if abs(dr - row["dr_mm"]) > 0.5 and not any(abs(r["dr_mm"] - reference_zones.get(r["dap"], (r["dr_mm"],))[0]) > 0.5 for r in native.daily if r["dap"] < row["dap"] and r["zr_m"] >= 1.49):
                print(f"FIRST MATURE ROOT DIFFERENCE DAP {row['dap']} native {row['dr_mm']:.2f}/{row['taw_mm']:.2f} reference {dr:.2f}/{taw:.2f}")
        other = ref.get(str(row["date"]))
        if "--trace" in sys.argv and (1 <= row["dap"] <= 10 or row["irr_mm"] > 0 or "--late" in sys.argv and 150 <= row["dap"] <= 180):
            print(f"NAT DAP {row['dap']} zr {row['zr_m']:.3f} dr/taw {row['dr_mm']:.2f}/{row['taw_mm']:.2f} "
                  f"es/tr {row['es_mm']:.2f}/{row['tr_pot_mm']:.2f} irr {row['irr_mm']:.2f}")
        if other and "--smt" in sys.argv and (row["irr_mm"] > 0 or other["irrigation_mm"] > 0):
            print(f"{row['date']} irrigation {row['irr_mm']:.2f}/{other['irrigation_mm']:.2f} "
                  f"depletion {row['dr_mm']:.2f}/{row['taw_mm']:.2f}")
        if other and (row["dap"] % 20 == 0 or row is native.daily[-1]):
            print(f"DAP {row['dap']:3d} CC {row['cc']:.4f}/{other['cc']:.4f} "
                  f"B {row['biomass_t_ha']:.3f}/{other['biomass_t_ha'] / 100:.3f} "
                  f"HI {row['hi_ref']:.4f}/{other['hi']:.4f} "
                  f"Tr {row['tr_mm']:.3f}/{other['transpiration_mm']:.3f}")


if __name__ == "__main__":
    main()
