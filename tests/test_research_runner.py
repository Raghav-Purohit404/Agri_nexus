import pytest
from pydantic import ValidationError


@pytest.mark.parametrize("seed", [-1, 2**31])
def test_research_requests_reject_unusable_seeds(seed):
    from farm_twin.research.api import ExecutionRequest, ResearchRequest

    with pytest.raises(ValidationError):
        ResearchRequest(study="FT03", seed=seed)
    with pytest.raises(ValidationError):
        ExecutionRequest(dataset_id="example", total=1, seed=seed)


def test_heat_runner_reuses_first_replication(tmp_path, monkeypatch):
    import json

    from farm_twin.research.experiments.run import run_study

    calls = []

    def evaluate(seed):
        calls.append(seed)
        return {"seed": seed}

    monkeypatch.setattr("farm_twin.research.heat_study.evaluate_heat", evaluate)
    bundle = run_study("FT01", "development", 17, tmp_path)
    result = json.loads((bundle / "results.json").read_text(encoding="utf8"))
    assert calls == [17, 18, 19]
    assert result["synthetic_policy_comparison"] == result["replications"][0]["result"]
