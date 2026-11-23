"""tests/halo/test_types.py

Unit tests for HALO data types, enums, and configuration models.
"""

from __future__ import annotations

from farm_twin.halo.config import HaloConfig
from farm_twin.halo.types import (
    CalibrationMeta,
    Modality,
    ObservationSet,
    ObservationTuple,
    PosteriorResult,
)


def test_modality_enum_values() -> None:
    expected = {"YIELD", "CANOPY_PHOTO", "SAT_COVER", "SOIL_MOISTURE", "PHENOLOGY_DATE", "STAND_COUNT"}
    actual = {m.value for m in Modality}
    assert actual == expected


def test_observation_tuple_and_set() -> None:
    obs1 = ObservationTuple(
        modality=Modality.CANOPY_PHOTO,
        t_days=25.0,
        value=0.45,
        sigma=0.04,
        provenance="MEASURED",
        zone_id="zone_north",
    )
    obs2 = ObservationTuple(
        modality=Modality.SOIL_MOISTURE,
        t_days=25.0,
        value=0.18,
        sigma=0.02,
        provenance="MEASURED",
        zone_id="zone_north",
    )
    obs_set = ObservationSet(
        zone_id="zone_north",
        season="2025-2026",
        observations=[obs1, obs2],
    )
    assert obs_set.count == 2
    assert len(obs_set.by_modality(Modality.CANOPY_PHOTO)) == 1
    assert obs_set.by_modality(Modality.YIELD) == []


def test_halo_config_app_c_defaults() -> None:
    cfg = HaloConfig()
    assert cfg.n_isab_layers == 4
    assert cfg.n_inducing_points == 16
    assert cfg.d_model == 128
    assert cfg.n_heads == 4
    assert cfg.pma_seeds == 4
    assert cfg.e_z_dim == 256
    assert cfg.spline_coupling_layers == 8
    assert cfg.spline_bins == 8
    assert cfg.spline_tail_bound == 5.0
    assert cfg.fm_layers == 4
    assert cfg.fm_hidden_dim == 256
    assert cfg.fm_ode_steps == 50
    assert cfg.learning_rate == 3e-4
    assert cfg.batch_size == 512
    assert cfg.mask_beta_a == 2.0
    assert cfg.mask_beta_b == 2.0
    assert cfg.discrepancy_yield_bias_log_sigma == 0.10
    assert cfg.discrepancy_sensor_bias_sigma == 0.03
    assert cfg.n_posterior_draws == 256
    assert cfg.n_sbc_draws == 1000
    assert cfg.conformal_alpha == 0.10
    assert cfg.typicality_percentile == 0.99
    assert cfg.max_inference_latency_ms == 10.0


def test_posterior_result_instantiation() -> None:
    meta = CalibrationMeta(
        data_hash="abc123data",
        simulator_hash="sim456hash",
        prior_hash="prior789hash",
        obs_process_hash="obs012hash",
        code_commit="commit345",
    )
    draws = [[14.5, 0.88, 1.2], [15.1, 0.90, 1.1]]
    post = PosteriorResult(
        draws=draws,
        log_prob=-4.2,
        marginal_summaries={"WP": {"mean": 14.8, "std": 0.3}},
        calibration_meta=meta,
        status="CANDIDATE",
    )
    assert post.status == "CANDIDATE"
    assert post.calibration_meta.data_hash == "abc123data"
    assert post.log_prob == -4.2
