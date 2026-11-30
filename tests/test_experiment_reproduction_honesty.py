"""Historical E1-E4 scripts must never emit their former fabricated metrics."""
import pytest

from experiments.reproduce_e1_emulator import run_experiment_e1
from experiments.reproduce_e2_assimilation import run_experiment_e2
from experiments.reproduce_e3_hybrid_calibration import run_experiment_e3
from experiments.reproduce_e4_voi_sampling import run_experiment_e4


@pytest.mark.parametrize(
    ("runner", "reason_fragment"),
    [
        (run_experiment_e1, "3.1.0"),
        (run_experiment_e2, "observations"),
        (run_experiment_e3, "calibrated multiplier"),
        (run_experiment_e4, "verified price"),
    ],
)
def test_e1_e4_scripts_report_not_run_until_required_evidence_exists(runner, reason_fragment):
    report = runner(seed=42)
    assert report["status"] == "NOT RUN"
    assert report["measured"] == "NOT MEASURED"
    assert reason_fragment.lower() in report["reason"].lower()
    assert "metrics" not in report and "ladder_results" not in report and "evsi_ranking" not in report
