"""
FILE: farm_twin/calibration/backends.py
PURPOSE: CalibrationBackend implementations (MultiplierBackend, AbcSmcBackend, HaloBackend fallback stub)
and identifiability diagnostics.
"""

from __future__ import annotations
from numpy.typing import NDArray

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from farm_twin.halo.interfaces import CalibrationBackend
from farm_twin.halo.types import CalibrationMeta, Modality, ObservationSet, PosteriorResult


@dataclass(frozen=True)
class IdentifiabilityReport:
    identifiable: bool
    n_observations: int
    n_parameters: int
    warnings: list[str]


def check_identifiability(
    obs_sets: Sequence[ObservationSet],
    param_names: Sequence[str],
    *,
    level: str | None = None,
    prior_sd: dict[str, float] | None = None,
    posterior_sd: dict[str, float] | None = None,
) -> IdentifiabilityReport:
    """Check basic structural identifiability before accepting a calibration fit."""
    all_obs = [o for s in obs_sets for o in s.observations]
    n_obs = len(all_obs)
    n_params = len(param_names)
    warnings: list[str] = []
    minimum_observations = 5 * n_params if (level or "").upper() == "PLOT" else n_params
    if n_obs < minimum_observations:
        comparator = "5 * n_parameters" if (level or "").upper() == "PLOT" else "n_parameters"
        warnings.append(f"underdetermined: {n_obs} observations < {comparator} ({minimum_observations})")
    if prior_sd is not None and posterior_sd is not None:
        for name in param_names:
            if name in prior_sd and name in posterior_sd and prior_sd[name] > 0:
                contraction = 1.0 - posterior_sd[name] / prior_sd[name]
                if contraction < 0.20 - 1e-12:
                    warnings.append(f"not_identified_contraction:{name} ({contraction:.3f} < 0.200)")
    modalities = {o.modality for o in all_obs}
    if Modality.YIELD not in modalities:
        warnings.append("no_yield_observations: yield-gap / HI parameters unidentifiable")
    return IdentifiabilityReport(
        identifiable=len(warnings) == 0,
        n_observations=n_obs,
        n_parameters=n_params,
        warnings=warnings,
    )


def _make_meta(obs_sets: list[ObservationSet], priors: dict[str, Any], tag: str) -> CalibrationMeta:
    data_str = json.dumps([(s.zone_id, s.season, s.count) for s in obs_sets], sort_keys=True)
    prior_str = json.dumps({k: str(v) for k, v in priors.items()}, sort_keys=True)
    return CalibrationMeta(
        data_hash=hashlib.sha256(data_str.encode()).hexdigest()[:16],
        simulator_hash="aquacrop_native_pass1",
        prior_hash=hashlib.sha256(prior_str.encode()).hexdigest()[:16],
        obs_process_hash=tag,
        code_commit="local",
    )


def _summarize_draws(draws: NDArray[Any], names: Sequence[str]) -> dict[str, dict[str, float]]:
    summaries: dict[str, dict[str, float]] = {}
    for idx, name in enumerate(names):
        col = draws[:, idx]
        summaries[name] = {
            "mean": float(np.mean(col)),
            "std": float(np.std(col)),
            "q05": float(np.quantile(col, 0.05)),
            "q95": float(np.quantile(col, 0.95)),
        }
    return summaries


class MultiplierBackend:
    """Normal-Normal conjugate yield-gap multiplier backend (E2 baseline)."""

    def __init__(self, *, n_draws: int = 256, baseline_yield_t_ha: float = 4.0, seed: int = 0) -> None:
        self.n_draws = n_draws
        self.baseline_yield_t_ha = baseline_yield_t_ha
        self.seed = seed

    def fit(
        self,
        obs_sets: list[ObservationSet],
        priors: dict[str, Any],
        hierarchy: dict[str, Any],
    ) -> PosteriorResult:
        rng = np.random.default_rng(self.seed)
        mu0, sd0 = priors.get("multiplier", (1.0, 0.25))
        yield_obs = [
            o for s in obs_sets for o in s.observations if o.modality == Modality.YIELD
        ]
        prec0 = 1.0 / max(sd0**2, 1e-6)
        prec_lik = sum(
            1.0 / max((o.sigma / max(self.baseline_yield_t_ha, 1e-6)) ** 2, 1e-6)
            for o in yield_obs
        )
        weighted_obs = sum(
            (o.value / max(self.baseline_yield_t_ha, 1e-6))
            / max((o.sigma / max(self.baseline_yield_t_ha, 1e-6)) ** 2, 1e-6)
            for o in yield_obs
        )
        post_var = 1.0 / (prec0 + prec_lik)
        post_mean = post_var * (prec0 * mu0 + weighted_obs)
        draws = rng.normal(post_mean, np.sqrt(post_var), size=(self.n_draws, 1))
        return PosteriorResult(
            draws=draws.tolist(),
            log_prob=0.0,
            marginal_summaries=_summarize_draws(draws, ["multiplier"]),
            hyper_posterior={"backend": "MultiplierBackend", "hierarchy": hierarchy},
            calibration_meta=_make_meta(obs_sets, priors, "multiplier_v1"),
            status="CANDIDATE",
        )


class AbcSmcBackend:
    """Approximate Bayesian Computation (importance-weighted quantile filter) calibration backend."""

    def __init__(self, *, n_particles: int = 256, accept_quantile: float = 0.25, seed: int = 0) -> None:
        self.n_particles = n_particles
        self.accept_quantile = accept_quantile
        self.seed = seed

    def fit(
        self,
        obs_sets: list[ObservationSet],
        priors: dict[str, Any],
        hierarchy: dict[str, Any],
    ) -> PosteriorResult:
        rng = np.random.default_rng(self.seed)
        names = list(priors.keys()) or ["multiplier"]
        prior_samples = np.column_stack(
            [
                rng.normal(float(priors[k][0]), float(priors[k][1]), size=self.n_particles)
                if k in priors
                else rng.normal(1.0, 0.25, size=self.n_particles)
                for k in names
            ]
        )
        yield_vals = [o.value for s in obs_sets for o in s.observations if o.modality == Modality.YIELD]
        target = float(np.mean(yield_vals)) / 4.0 if yield_vals else 1.0
        dists = np.abs(prior_samples[:, 0] - target)
        thresh = float(np.quantile(dists, self.accept_quantile))
        accepted = prior_samples[dists <= thresh]
        if len(accepted) == 0:
            accepted = prior_samples[:16]
        return PosteriorResult(
            draws=accepted.tolist(),
            log_prob=float(-np.mean(dists[dists <= thresh])),
            marginal_summaries=_summarize_draws(accepted, names),
            hyper_posterior={"backend": "AbcSmcBackend", "threshold": thresh, "hierarchy": hierarchy},
            calibration_meta=_make_meta(obs_sets, priors, "abc_smc_v1"),
            status="CANDIDATE",
        )


class HaloBackend:
    """HALO CalibrationBackend seam that delegates to fallback when HALO torch runtime is absent."""

    def __init__(self, fallback: CalibrationBackend | None = None) -> None:
        self.fallback: CalibrationBackend = fallback or MultiplierBackend()

    def fit(
        self,
        obs_sets: list[ObservationSet],
        priors: dict[str, Any],
        hierarchy: dict[str, Any],
    ) -> PosteriorResult:
        res = self.fallback.fit(obs_sets, priors, hierarchy)
        meta_hp = dict(res.hyper_posterior)
        meta_hp["delegated_to"] = type(self.fallback).__name__
        return res.model_copy(update={"hyper_posterior": meta_hp})
