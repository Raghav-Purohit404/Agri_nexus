"""farm_twin.halo.config

FULL CONFIGURATION MODEL FOR HALO.
Stores all default hyperparameters and architectural specifications from HALO Appendix C.

PURPOSE:
    Provides a validated, typed configuration container for the Set Encoder,
    Spline / Flow Matching heads, discrepancy priors, training curricula,
    conformal calibration, and sequential experimental design.

UPSTREAM / DOWNSTREAM:
    - Upstream: None
    - Downstream: All farm_twin.halo.* modules

MILESTONE: M0 (Foundation)
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class HaloConfig(BaseModel):
    """HALO model hyperparameters per Appendix C and Section 5."""
    model_config = ConfigDict(frozen=True)

    # Set Encoder (ISAB / MAB / PMA)
    d_tok: int = Field(default=32, description="Dimension of projected token embedding (E5.1)")
    d_model: int = Field(default=128, description="Latent representation dimension (d=128)")
    n_isab_layers: int = Field(default=4, description="Number of ISAB layers (ISAB x4)")
    n_inducing_points: int = Field(default=16, description="Number of inducing points (m=16)")
    n_heads: int = Field(default=4, description="Attention heads (heads=4)")
    pma_seeds: int = Field(default=4, description="Pooling by Multihead Attention seeds (PMA seeds=4)")
    e_z_dim: int = Field(default=256, description="Context embedding dimension (e_z=256)")
    weather_perceiver_latents: int = Field(default=8, description="Latent count in Weather Perceiver (8)")

    # Spline Flow Head (PosteriorHead 1)
    spline_coupling_layers: int = Field(default=8, description="Spline flow coupling layers (8)")
    spline_hidden_layers: int = Field(default=3, description="Coupling network hidden layers (3)")
    spline_hidden_dim: int = Field(default=128, description="Coupling network hidden units (128)")
    spline_bins: int = Field(default=8, description="Number of spline intervals/bins (8)")
    spline_tail_bound: float = Field(default=5.0, description="Linear tail bound (5.0)")

    # Flow Matching Head (PosteriorHead 2)
    fm_layers: int = Field(default=4, description="Flow matching MLP layers (4)")
    fm_hidden_dim: int = Field(default=256, description="Flow matching hidden units (256)")
    fm_ode_steps: int = Field(default=50, description="Number of integration steps for sampling (50)")

    # Training and Optimization
    batch_size: int = Field(default=512, description="Training batch size (512)")
    learning_rate: float = Field(default=3e-4, description="Peak learning rate for AdamW (3e-4)")
    weight_decay: float = Field(default=1e-4, description="Weight decay for AdamW (1e-4)")
    grad_clip_norm: float = Field(default=5.0, description="Gradient clipping max norm (5.0)")
    lr_schedule: str = Field(default="cosine", description="LR scheduler type ('cosine')")

    # Observation Token Masking (Dropout)
    mask_beta_a: float = Field(default=2.0, description="Beta distribution parameter a for masking (2.0)")
    mask_beta_b: float = Field(default=2.0, description="Beta distribution parameter b for masking (2.0)")
    min_keep_tokens: int = Field(default=1, description="Minimum tokens preserved during masking")

    # HALO-Delta (Discrepancy Prior)
    discrepancy_yield_bias_log_sigma: float = Field(default=0.10, description="Yield bias log-normal sigma (0.10)")
    discrepancy_timing_error_days: float = Field(default=7.5, description="Phenology timing error range (+-5-10 d)")
    discrepancy_stress_min: float = Field(default=0.7, description="Stress factor distortion lower bound (x0.7)")
    discrepancy_stress_max: float = Field(default=1.3, description="Stress factor distortion upper bound (x1.3)")
    discrepancy_sensor_bias_sigma: float = Field(default=0.03, description="Sensor bias standard deviation (0.03)")

    # Inference & Diagnostics
    n_posterior_draws: int = Field(default=256, description="Posterior parameter sample size at inference (M=256)")
    n_sbc_draws: int = Field(default=1000, description="Posterior sample size for SBC evaluation (1000)")
    conformal_alpha: float = Field(default=0.10, description="Significance level for 90% coverage (alpha=0.10)")
    min_held_out_seasons: int = Field(default=3, description="Minimum held-out seasons for conformal calibration (>=3)")
    typicality_percentile: float = Field(default=0.99, description="Typicality density threshold percentile (0.99)")
    max_inference_latency_ms: float = Field(default=10.0, description="Latency SLA per zone on CPU (<=10 ms)")
