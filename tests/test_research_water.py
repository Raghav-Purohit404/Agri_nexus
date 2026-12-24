"""Water-model handoff and censored outage checks."""
import pytest

from farm_twin.models.soil.water_balance import DailyForcing, WaterColumn, WaterLayer
from farm_twin.research.outage import OutageRun, fit_outages
from farm_twin.research.control import Channel, Turn
from farm_twin.research.water_replay import PlotWater, replay_delivery, replay_controller


def test_litres_to_daily_water_model():
    layer = WaterLayer(top_m=0, bottom_m=.5, theta=.2, theta_wp=.1, theta_fc=.25,
                       theta_sat=.4, ksat_mm_day=20, tau=.3)
    plots = {"p": PlotWater(100., WaterColumn(layers=[layer]))}
    result = replay_delivery(plots, {"p": 500.}, {"p": DailyForcing()})
    assert result["p"]["flux"].irrigation_net_mm == pytest.approx(5.)
    assert plots["p"].column.layers[0].theta == .2
    with pytest.raises(ValueError):
        replay_delivery(plots, {}, {"p": DailyForcing()})


def test_outage_survival_is_conditional_and_decreasing():
    model = fit_outages([OutageRun(((0.,), (1.,)), True), OutageRun(((0.,), (0.,)), False)], penalty=1.)
    survival = model.residual_survival(((0.,), (1.,), (2.,)))
    assert 1 >= survival[0] >= survival[1] >= survival[2] >= 0


def test_controller_carries_channel_and_soil_across_days():
    layer = WaterLayer(top_m=0, bottom_m=.5, theta=.2, theta_wp=.1, theta_fc=.25,
                       theta_sat=.4, ksat_mm_day=20, tau=.3)
    plots = {p: PlotWater(100., WaterColumn(layers=[layer])) for p in ("a", "b")}
    channel = Channel(capacity_l=100.)
    turns = ((Turn("a", 10., 10., 20.),), (Turn("a", 10., 10., 20., False), Turn("b", 10., 10., 20.)))
    forcing = ({p: DailyForcing() for p in plots},) * 2
    result = replay_controller(plots, turns, forcing, channel)
    assert result["totals"] == {"pumped_l": 200., "delivered_l": 160., "channel_loss_l": 20.}
    assert result["final_channel"].residual_l == 20.
    assert result["days"][0]["water"]["a"]["flux"].irrigation_net_mm == pytest.approx(.8)
    assert result["days"][1]["water"]["b"]["flux"].irrigation_net_mm == pytest.approx(.8)
    assert channel.residual_l == 0.
    assert plots["a"].column.layers[0].theta == .2
