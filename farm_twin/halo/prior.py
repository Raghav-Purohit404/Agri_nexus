"""farm_twin.halo.prior

PURPOSE:
    Defines the hierarchical Bayesian parameter prior distribution over physical crop,
    soil, and management parameters. Supports farm -> plot -> zone multi-level pooling
    and invertible bijective transforms to unconstrained space for flow modeling.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.1 (Training distribution), Eq. E2.1.
    - Master Technical Reference: Section 15.3, Eq. E15.1–E15.3.

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.halo.types (ParameterSpec), farm_twin.halo.config (HaloConfig)
    - Downstream: farm_twin.halo.train, farm_twin.halo.infer, farm_twin.halo.obs_process

MILESTONE: M0 (Priors & Foundation)

WHAT TO CODE:
    1. transform_to_unconstrained(theta: dict[str, float], specs: list[ParameterSpec]) -> dict[str, float]
       Maps bounded physical parameters to (-inf, +inf) via logit or log transforms.
    2. transform_to_constrained(theta_unconstrained: dict[str, float], specs: list[ParameterSpec]) -> dict[str, float]
       Maps unconstrained parameters back to physical bounding box.
    3. sample_hyperprior(rng: np.random.Generator, n_samples: int = 1) -> dict[str, NDArray[Any]]
       Samples regional hyperprior parameters eta = (mu_eta, tau_eta).
    4. sample_hierarchy(eta: dict[str, NDArray[Any]], hierarchy_tree: dict[str, Any], rng: np.random.Generator) -> dict[str, dict[str, float]]
       Samples parameters down the hierarchy: regional -> farm -> plot -> zone.
    5. compute_prior_hash(specs: list[ParameterSpec], hyper_config: dict[str, Any]) -> str
       Computes SHA-256 hash of the complete prior specification for audit trails.
"""

from __future__ import annotations

import hashlib
import json
import math
from typing import TYPE_CHECKING, Any
import numpy as np
from numpy.typing import NDArray

from farm_twin.halo.types import ParameterSpec

if TYPE_CHECKING:
    pass


def transform_to_unconstrained(
    theta: dict[str, float],
    specs: list[ParameterSpec],
) -> dict[str, float]:
    """PURPOSE: Map bounded physical parameters to unconstrained real space.
    ARGS:
        theta: dict of param_name -> scalar float in physical units.
        specs: list of ParameterSpec defining bounds [lower, upper] and transform.
    RETURNS:
        dict of param_name -> float in (-inf, +inf).
    VARS:
        u: float, normalized value in (0, 1).
        x: float, transformed real value.
    EQUATIONS:
        Logit: x = logit((theta - lower) / (upper - lower)) = ln(u / (1 - u))
        Log: x = ln(theta - lower)
        Identity: x = theta
    STEPS:
        1 Iterate over specs.
        2 Normalize theta[name] into (0, 1) using bounds.
        3 Apply specified bijection (logit/log).
        4 Guard against exact boundary saturation (+-1e-7 epsilon).
    CONFIG:
        None (uses ParameterSpec.bounds and transform).
    SPEC:
        HALO Section 5.1; Master Ref E15.1.
    READS:
        farm_twin.halo.types.ParameterSpec
    NOTES:
        Flows and neural encoders train in unconstrained space. Never feed raw bounded variables directly.
    TEST:
        tests/halo/test_benchmarks.py::test_prior_invertibility
    """
    _validate_spec_names(specs)
    if set(theta) != {spec.name for spec in specs}:
        raise ValueError("theta keys must exactly match the parameter specifications")

    transformed: dict[str, float] = {}
    epsilon = 1e-7
    for spec in specs:
        value = float(theta[spec.name])
        lower, upper = spec.bounds
        _validate_bounds(spec.name, lower, upper)
        if not math.isfinite(value) or value < lower or value > upper:
            raise ValueError(f"{spec.name} must be finite and inside [{lower}, {upper}]")

        if spec.transform == "identity":
            transformed[spec.name] = value
        elif spec.transform == "log":
            distance = value - lower
            if distance <= 0.0:
                raise ValueError(f"{spec.name} must be greater than its lower bound for log transform")
            transformed[spec.name] = math.log(distance)
        elif spec.transform == "logit":
            unit = (value - lower) / (upper - lower)
            unit = min(max(unit, epsilon), 1.0 - epsilon)
            transformed[spec.name] = math.log(unit) - math.log1p(-unit)
        else:
            raise ValueError(f"unsupported transform {spec.transform!r} for {spec.name}")
    return transformed


def transform_to_constrained(
    theta_unconstrained: dict[str, float],
    specs: list[ParameterSpec],
) -> dict[str, float]:
    """PURPOSE: Invert unconstrained parameters back to bounded physical domain.
    ARGS:
        theta_unconstrained: dict of param_name -> unconstrained real float.
        specs: list of ParameterSpec with target physical bounds.
    RETURNS:
        dict of param_name -> bounded physical float.
    VARS:
        u: float, sigmoid(x) in (0, 1).
        theta: float, physical value.
    EQUATIONS:
        Sigmoid: u = 1 / (1 + exp(-x))
        Physical: theta = lower + (upper - lower) * u
    STEPS:
        1 Iterate over specs.
        2 Apply inverse bijection (sigmoid or exp).
        3 Rescale to [lower, upper] domain.
    CONFIG:
        None.
    SPEC:
        HALO Section 5.1; Master Ref E15.1.
    READS:
        farm_twin.halo.types.ParameterSpec
    NOTES:
        Must strictly satisfy: transform_to_constrained(transform_to_unconstrained(th)) == th within 1e-6.
    TEST:
        tests/halo/test_benchmarks.py::test_prior_invertibility
    """
    _validate_spec_names(specs)
    if set(theta_unconstrained) != {spec.name for spec in specs}:
        raise ValueError("unconstrained parameter keys must exactly match the specifications")

    constrained: dict[str, float] = {}
    for spec in specs:
        value = float(theta_unconstrained[spec.name])
        lower, upper = spec.bounds
        _validate_bounds(spec.name, lower, upper)
        if not math.isfinite(value):
            raise ValueError(f"unconstrained {spec.name} must be finite")

        if spec.transform == "identity":
            physical = value
        elif spec.transform == "log":
            # Reject overflow explicitly rather than silently returning infinity.
            try:
                physical = lower + math.exp(value)
            except OverflowError as exc:
                raise ValueError(f"unconstrained {spec.name} overflows its log transform") from exc
        elif spec.transform == "logit":
            if value >= 0.0:
                reciprocal = math.exp(-value)
                unit = 1.0 / (1.0 + reciprocal)
            else:
                exponential = math.exp(value)
                unit = exponential / (1.0 + exponential)
            physical = lower + (upper - lower) * unit
        else:
            raise ValueError(f"unsupported transform {spec.transform!r} for {spec.name}")

        if not lower <= physical <= upper:
            raise ValueError(f"inverse transform for {spec.name} falls outside [{lower}, {upper}]")
        constrained[spec.name] = physical
    return constrained


def _validate_spec_names(specs: list[ParameterSpec]) -> None:
    names = [spec.name for spec in specs]
    if any(not name for name in names) or len(names) != len(set(names)):
        raise ValueError("parameter names must be non-empty and unique")


def _validate_bounds(name: str, lower: float, upper: float) -> None:
    if not math.isfinite(lower) or not math.isfinite(upper) or lower >= upper:
        raise ValueError(f"{name} must have finite, strictly increasing bounds")


def sample_hyperprior(
    rng: np.random.Generator,
    n_samples: int = 1,
) -> dict[str, NDArray[Any]]:
    """PURPOSE: Sample regional hyperprior parameters eta = (mu_eta, tau_eta).
    ARGS:
        rng: numpy Generator instance (no global seed).
        n_samples: number of hyperprior parameter vectors to draw.
    RETURNS:
        dict of param_name -> array of shape (n_samples, 2) containing (mu, tau).
    VARS:
        mu_eta: (n_samples,) normal draw for regional center.
        tau_eta: (n_samples,) half-normal or log-normal draw for regional dispersion.
    EQUATIONS:
        E2.1: mu_k ~ Normal(mu_0, sigma_0^2), tau_k ~ HalfNormal(s_0)
    STEPS:
        1 Sample mu_k from broad normal distribution centered at literature default.
        2 Sample tau_k from half-normal scale distribution.
        3 Package into dictionary per parameter.
    CONFIG:
        HaloConfig.e_z_dim
    SPEC:
        HALO Section 5.1, Eq. E2.1.
    READS:
        farm_twin.halo.types.ParameterSpec
    NOTES:
        Ensures diverse farm-level variations during synthetic tuple generation.
    TEST:
        tests/halo/test_benchmarks.py::test_hyperprior_sampling
    """
    # TODO(you): step 1: sample mu_k from Normal
    # TODO(you): step 2: sample tau_k from HalfNormal
    # TODO(you): step 3: assemble dictionary
    raise NotImplementedError("HALO:prior.sample_hyperprior: see docstring")


def sample_hierarchy(
    eta: dict[str, NDArray[Any]],
    hierarchy_tree: dict[str, Any],
    rng: np.random.Generator,
) -> dict[str, dict[str, float]]:
    """PURPOSE: Sample parameters hierarchically from regional to farm, plot, and zone.
    ARGS:
        eta: dict containing hyper-parameters (mu, tau) per physical parameter.
        hierarchy_tree: structure mapping farm_id -> plot_ids -> zone_ids.
        rng: numpy Generator instance.
    RETURNS:
        dict of zone_id -> {param_name: value} in physical units.
    VARS:
        theta_farm: farm-level sample ~ Normal(mu_eta, tau_farm^2).
        theta_plot: plot-level sample ~ Normal(theta_farm, tau_plot^2).
        theta_zone: zone-level sample ~ Normal(theta_plot, tau_zone^2).
    EQUATIONS:
        E2.1:
        log f_farm ~ Normal(mu_reg, tau_reg^2)
        log f_plot ~ Normal(log f_farm, tau_farm^2)
        log f_zone ~ Normal(log f_plot, tau_zone^2)
    STEPS:
        1 Draw farm-level center from regional hyperprior.
        2 For each plot in farm, draw plot perturbation.
        3 For each zone in plot, draw zone perturbation (e.g. yield-gap multiplier).
        4 Transform all draws to constrained physical domain.
    CONFIG:
        None.
    SPEC:
        HALO Section 5.1, Eq. E2.1; Master Ref Section 15.3.
    READS:
        farm_twin.state.hierarchy
    NOTES:
        Zone level applies only to parameters with spatial variation (e.g. soil Ksat, yield-gap f).
    TEST:
        tests/halo/test_benchmarks.py::test_hierarchical_shrinkage
    """
    # TODO(you): step 1: draw farm-level parameters
    # TODO(you): step 2: draw plot-level variations
    # TODO(you): step 3: draw zone-level variations
    # TODO(you): step 4: transform to constrained bounds
    raise NotImplementedError("HALO:prior.sample_hierarchy: see docstring")


def compute_prior_hash(
    specs: list[ParameterSpec],
    hyper_config: dict[str, Any],
) -> str:
    """PURPOSE: Compute deterministic SHA-256 hash of parameter prior specification.
    ARGS:
        specs: list of ParameterSpec.
        hyper_config: dictionary of hyperprior hyperparameters.
    RETURNS:
        Hex-encoded SHA-256 hash string (prior_hash).
    VARS:
        canonical_str: serialized canonical representation of specs and bounds.
    EQUATIONS:
        H_prior = SHA256(JSON(canonical_specs))
    STEPS:
        1 Sort specs alphabetically by parameter name.
        2 Serialize names, kinds, bounds, and transforms into canonical JSON string.
        3 Compute and return SHA-256 digest.
    CONFIG:
        None.
    SPEC:
        HALO Section 5.8; Master Ref Section 2.6.
    READS:
        farm_twin.halo.types.CalibrationMeta
    NOTES:
        Stored in CalibrationMeta and PosteriorResult for reproducibility.
    TEST:
        tests/halo/test_types.py::test_calibration_meta_hashes
    """
    _validate_spec_names(specs)
    canonical_specs = [
        {
            "name": spec.name,
            "kind": spec.kind,
            "bounds": [float(spec.bounds[0]), float(spec.bounds[1])],
            "transform": spec.transform,
        }
        for spec in sorted(specs, key=lambda item: item.name)
    ]
    try:
        canonical = json.dumps(
            {"specs": canonical_specs, "hyper_config": hyper_config},
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("prior configuration must contain only finite JSON-compatible values") from exc
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
