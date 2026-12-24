import pytest

from farm_twin.research.study_batch import BatchConfig, load_checkpoint, run_batch


def test_resume_matches_uninterrupted_and_detects_corruption(tmp_path, monkeypatch):
    calls = []

    def kernel(study, mode, seed, output):
        import json
        calls.append(seed)
        path = output / str(seed)
        path.mkdir(parents=True, exist_ok=True)
        (path / "results.json").write_text(json.dumps({"seed": seed}), encoding="utf8")
        (path / "manifest.json").write_text(json.dumps({"seed": seed}), encoding="utf8")
        return path

    monkeypatch.setattr("farm_twin.research.experiments.run.run_study", kernel)
    config = BatchConfig(study="FT03", seed=10, repetitions=3)
    run_batch(config, tmp_path, max_units=1)
    assert calls == [10]
    units = run_batch(config, tmp_path)
    assert calls == [10, 11, 12]
    assert len(units) == 3
    assert run_batch(config, tmp_path) == units
    (tmp_path / units[0]["bundle"] / "results.json").write_text("changed", encoding="utf8")
    with pytest.raises(ValueError, match="integrity"):
        load_checkpoint(tmp_path / "checkpoint.json", config)


def test_configuration_cannot_change_on_resume(tmp_path, monkeypatch):
    import json
    from farm_twin.research.study_batch import save_checkpoint
    config = BatchConfig(study="FT01")
    path = tmp_path / "checkpoint.json"
    save_checkpoint(path, config, [])
    assert json.loads(path.read_text())["units"] == []
    with pytest.raises(ValueError, match="configuration"):
        load_checkpoint(path, BatchConfig(study="FT02"))


def test_cli_resolves_runner_before_entrypoint(tmp_path):
    import json
    import subprocess
    import sys

    config = tmp_path / "config.json"
    config.write_text(json.dumps({"study": "FT03"}), encoding="utf8")
    result = subprocess.run(
        [sys.executable, "-m", "farm_twin.research.study_batch", "--config", str(config),
         "--directory", str(tmp_path / "run"), "--max-units", "0"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == []


def test_time_budget_stops_only_between_completed_units(tmp_path, monkeypatch):
    import json
    import farm_twin.research.study_batch as batch

    ticks = iter([0., 0., 2.])
    monkeypatch.setattr(batch, "monotonic", lambda: next(ticks))

    def kernel(study, mode, seed, output):
        path = output / str(seed)
        path.mkdir(parents=True)
        (path / "results.json").write_text(json.dumps({"seed": seed}), encoding="utf8")
        (path / "manifest.json").write_text(json.dumps({"seed": seed}), encoding="utf8")
        return path

    monkeypatch.setattr("farm_twin.research.experiments.run.run_study", kernel)
    config = BatchConfig(study="FT03", repetitions=3)
    units = batch.run_batch(config, tmp_path, max_seconds=1)
    assert len(units) == 1
    assert batch.load_checkpoint(tmp_path / "checkpoint.json", config) == units


def test_invalid_time_budget_rejected(tmp_path):
    with pytest.raises(ValueError, match="max_seconds"):
        run_batch(BatchConfig(study="FT03"), tmp_path, max_seconds=float("nan"))


def test_resume_detects_manifest_tampering(tmp_path, monkeypatch):
    import json

    def kernel(study, mode, seed, output):
        path = output / str(seed)
        path.mkdir(parents=True)
        for name in ("results.json", "manifest.json"):
            (path / name).write_text(json.dumps({"seed": seed}), encoding="utf8")
        return path

    monkeypatch.setattr("farm_twin.research.experiments.run.run_study", kernel)
    config = BatchConfig(study="FT03")
    units = run_batch(config, tmp_path)
    (tmp_path / units[0]["bundle"] / "manifest.json").write_text("changed", encoding="utf8")
    with pytest.raises(ValueError, match="manifest integrity"):
        load_checkpoint(tmp_path / "checkpoint.json", config)
