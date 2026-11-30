"""Exercise FarmStateEngine scenario, intervention, and state-lineage branches."""
from datetime import date
from types import SimpleNamespace

from pydantic import BaseModel
import pytest

from farm_twin.state.engine import DailyForcing, FarmStateEngine


class _Meta(BaseModel):
    state_id: str
    parent_state_id: str | None = None


class _State(BaseModel):
    date: date
    meta: _Meta
    value: int = 1

    def validate_invariants(self) -> None:
        if self.value <= 0:
            raise ValueError("state value must be positive")


def test_engine_updates_lineage_and_state_date_without_mutating_parent() -> None:
    state = _State(date=date(2026, 1, 1), meta=_Meta(state_id="root"))
    engine = FarmStateEngine({"noop": lambda current, _forcing, _fluxes: (current, {})})
    next_state, fluxes, delta = engine.step(state, DailyForcing("2026-01-02", {}))
    assert next_state.date == date(2026, 1, 2)
    assert next_state.meta.parent_state_id == "root"
    assert next_state.meta.state_id.startswith("state_")
    assert state.date == date(2026, 1, 1)
    assert fluxes == {"noop": {}}
    assert delta.before_hash != delta.after_hash


def test_engine_hindcast_requires_executed_actions_and_non_dict_state_protocol() -> None:
    engine = FarmStateEngine({"noop": lambda current, forcing, _fluxes: (current, {"mode": forcing.mode})})
    not_executed = DailyForcing(
        "2026-01-01", {}, actual_interventions=({"kind": "irrigate", "status": "PLANNED"},), mode="hindcast",
    )
    with pytest.raises(ValueError, match="EXECUTED actual interventions"):
        engine.step({}, not_executed)

    with pytest.raises(TypeError, match="apply_intervention"):
        engine.step(object(), DailyForcing("2026-01-01", {}, planned_interventions=({"kind": "plant"},)))

    class _NotImplementedState:
        def apply_intervention(self, _action):
            raise NotImplementedError

    seen = []
    accepts_action = FarmStateEngine({
        "capture": lambda current, forcing, _fluxes: (seen.append(forcing.planned_interventions) or current, {}),
    })
    accepts_action.step(
        _NotImplementedState(),
        DailyForcing("2026-01-01", {}, planned_interventions=({"kind": "plant"},)),
    )
    assert seen == [({"kind": "plant"},)]


def test_engine_requires_materialized_scenario_and_matching_what_if_plan() -> None:
    engine = FarmStateEngine({"noop": lambda state, _forcing, _fluxes: (state, {})})
    with pytest.raises(ValueError, match="materialized forcings"):
        engine.run(SimpleNamespace(initial_state={}, forcings=None))
    with pytest.raises(ValueError, match="action list for every forcing day"):
        engine.what_if({}, [DailyForcing("2026-01-01", {})], [], seed=1)
    scenario = SimpleNamespace(initial_state={"v": 1}, forcings=[DailyForcing("2026-01-01", {})], seed=9)
    result = engine.run(scenario)
    assert result.seed == 9 and result.states == [{"v": 1}]
