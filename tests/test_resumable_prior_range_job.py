"""Tests for resumable chunk orchestration outside the reserved HALO package."""

from __future__ import annotations

import numpy as np
import pytest


def test_resumable_prior_range_job_completes_ten_thousand_hash_logged_runs(tmp_path) -> None:
    from farm_twin.calibration.prior_range_job import run_prior_range_job

    draws = np.linspace(0, 1, 10_000, dtype=float).reshape(-1, 1)
    bounds = np.array([[0.0, 1.0]])

    def deterministic_test_simulator(draw: np.ndarray) -> dict[str, float]:
        return {"response": float(draw[0] ** 2)}

    common = {
        "draws": draws,
        "prior_bounds": bounds,
        "simulator": deterministic_test_simulator,
        "output_dir": tmp_path,
        "in_range_bounds": np.array([[0.1, 0.9]]),
        "simulator_version": "labelled-test-callback-v1",
        "simulator_hash": "test-callback-hash",
        "prior_hash": "test-prior-hash",
        "code_commit": "test-code-commit",
        "seed": 17,
        "chunk_size": 256,
    }
    partial = run_prior_range_job(**common, max_new_runs=1024)
    assert partial.completed_runs == 1024
    assert partial.in_range_coverage == pytest.approx(24 / 1024)
    complete = run_prior_range_job(**common)
    assert complete.completed_runs == 10_000
    assert complete.in_range_coverage == pytest.approx(0.8, abs=0.001)
    assert complete.log_sha256
    resumed = run_prior_range_job(**common)
    assert resumed.completed_runs == 10_000
    assert resumed.log_sha256 == complete.log_sha256


def test_resumable_prior_range_job_rejects_manifest_mismatch_and_bad_ranges(tmp_path) -> None:
    from farm_twin.calibration.prior_range_job import run_prior_range_job

    draws = np.array([[0.25], [0.75]])
    common = {
        "draws": draws,
        "prior_bounds": np.array([[0.0, 1.0]]),
        "simulator": lambda value: float(value[0]),
        "output_dir": tmp_path,
        "simulator_version": "test-v1",
        "simulator_hash": "sim-hash",
        "prior_hash": "prior-hash",
        "code_commit": "commit-a",
        "seed": 4,
    }
    run_prior_range_job(**common, max_new_runs=1)
    with pytest.raises(ValueError, match="manifest differs"):
        run_prior_range_job(**{**common, "code_commit": "commit-b"})
    with pytest.raises(ValueError, match="outside prior bounds"):
        run_prior_range_job(**{**common, "draws": np.array([[1.2], [0.4]])})
