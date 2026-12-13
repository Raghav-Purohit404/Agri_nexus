import hashlib

import pytest

from experiments.manifests import ExperimentManifest, ManifestInput, load_manifest, prepare_experiment, resolve_inputs


def test_manifest_hashes_labeled_synthetic_inputs_and_resolves_paths(tmp_path):
    payload = b"SYNTHETIC_FIXTURE_ONLY\nvalue\n1\n"
    inputs = tmp_path / "data" / "inputs"
    inputs.mkdir(parents=True)
    source = inputs / "fixture.csv"
    source.write_bytes(payload)
    manifest = ExperimentManifest(
        experiment_id="E2_ASSIMILATION", seed=19, simulator_version="not-applicable",
        inputs=[ManifestInput(path="fixture.csv", sha256=hashlib.sha256(payload).hexdigest(), role="observations", synthetic=True)],
    )
    saved = inputs / "e2.manifest.json"
    saved.write_text(manifest.model_dump_json(), encoding="utf-8")
    loaded = load_manifest(saved)
    assert resolve_inputs(loaded, inputs)[0].read_bytes() == payload


def test_manifest_rejects_hash_mismatch_and_path_escape(tmp_path):
    inputs = tmp_path / "data" / "inputs"
    inputs.mkdir(parents=True)
    (inputs / "data.csv").write_text("x", encoding="utf-8")
    mismatch = ExperimentManifest(
        experiment_id="E1_EMULATOR", seed=1, simulator_version="3.1.0",
        inputs=[ManifestInput(path="data.csv", sha256="0" * 64, role="training", synthetic=False)],
    )
    with pytest.raises(ValueError, match="SHA-256"):
        resolve_inputs(mismatch, inputs)
    with pytest.raises(ValueError, match="relative path"):
        ManifestInput(path="../outside", sha256="0" * 64, role="training", synthetic=False)


def test_missing_manifest_runners_do_not_emit_metrics(tmp_path):
    result = prepare_experiment("E4_VOI_SAMPLING", tmp_path / "absent.json", input_root=tmp_path)
    assert result["status"] == "NOT RUN"
    assert result["measured"] == "NOT MEASURED"
    assert "manifest" in result["reason"].lower()
