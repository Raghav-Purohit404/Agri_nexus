"""Replay proposed plot volumes through the existing daily layered water model."""
from dataclasses import dataclass
from collections.abc import Mapping
from copy import deepcopy
from typing import TypedDict

from farm_twin.models.soil.water_balance import DailyForcing, LayeredWaterBalance, WaterColumn, WaterFluxes
from farm_twin.research.control import Channel, Turn


@dataclass(frozen=True)
class PlotWater:
    area_m2: float
    column: WaterColumn


class WaterReplay(TypedDict):
    state: WaterColumn
    flux: WaterFluxes


def replay_delivery(plots: Mapping[str, PlotWater], litres: Mapping[str, float],
                    forcing: Mapping[str, DailyForcing]) -> dict[str, WaterReplay]:
    """One daily step. Litres per square metre equals millimetres."""
    if set(plots) != set(litres) or set(plots) != set(forcing):
        raise ValueError("matching plot, delivery and forcing keys required")
    results: dict[str, WaterReplay] = {}
    model = LayeredWaterBalance()
    for key, plot in plots.items():
        if plot.area_m2 <= 0 or litres[key] < 0:
            raise ValueError("positive area and nonnegative delivery required")
        inputs = forcing[key].model_copy(update={"irrigation_gross_mm": litres[key]/plot.area_m2})
        state, flux = model.step(plot.column, inputs)
        results[key] = {"state": state, "flux": flux}
    return results


def replay_controller(
    plots: Mapping[str, PlotWater], turns: tuple[tuple[Turn, ...], ...],
    forcing: tuple[Mapping[str, DailyForcing], ...], channel: Channel,
) -> dict[str, object]:
    """Replay recorded turns and daily forcing, carrying channel and soil state forward."""
    if not turns or len(turns) != len(forcing) or not plots:
        raise ValueError("aligned nonempty daily turns and forcing required")
    current, pipe = deepcopy(dict(plots)), deepcopy(channel)
    days = []
    totals = {"pumped_l": 0., "delivered_l": 0., "channel_loss_l": 0.}
    for daily_turns, daily_forcing in zip(turns, forcing):
        if set(daily_forcing) != set(current):
            raise ValueError("forcing must cover every plot")
        delivered = dict.fromkeys(current, 0.)
        ledger = {"pumped_l": 0., "delivered_l": 0., "channel_loss_l": 0.}
        for turn in daily_turns:
            if turn.plot not in current:
                raise ValueError("turn references unknown plot")
            pumped, volume, lost = pipe.apply(turn)
            delivered[turn.plot] += volume
            ledger["pumped_l"] += pumped
            ledger["delivered_l"] += volume
            ledger["channel_loss_l"] += lost
        replay = replay_delivery(current, delivered, daily_forcing)
        current = {key: PlotWater(plot.area_m2, replay[key]["state"]) for key, plot in current.items()}
        for key in totals:
            totals[key] += ledger[key]
        days.append({"water": replay, "delivery_l": delivered, "channel": ledger,
                     "retained_l": pipe.residual_l})
    return {"days": days, "totals": totals, "final_plots": current, "final_channel": pipe}
