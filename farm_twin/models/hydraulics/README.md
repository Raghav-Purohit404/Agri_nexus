# `farm_twin.models.hydraulics`

Pressurized & drip irrigation hydraulics (`drip.py`).

## Public Entry Points
- `emitter_discharge_lph(k, head_m, x=0.5)`
- `hazen_williams_head_loss_m(length_m, flow_m3_h, diameter_mm, c_factor=150.0)`
- `pump_power_kw(flow_m3_h, head_m, efficiency)`
- `energy_kwh_per_m3(head_m, efficiency)`
- `emission_uniformity(emitter_flows_lph, cv=0.05, emitters_per_plant=1)`
- `christiansen_uniformity(depths_or_flows)`
- `schedule_within_power_windows(demand_m3, flow_m3_h, windows)`
- `dual_kc_wetting_factor(wetted_fraction, canopy_cover)`

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_hydraulics.py -v
```
