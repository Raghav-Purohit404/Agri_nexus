"""Tests for HALO's deterministic prior transforms and prior fingerprint."""
from __future__ import annotations

import pytest

from farm_twin.halo.prior import (
    compute_prior_hash,
    transform_to_constrained,
    transform_to_unconstrained,
)
from farm_twin.halo.types import ParameterSpec


@pytest.fixture
def specs() -> list[ParameterSpec]:
    return [
        ParameterSpec(name="bounded", kind="crop", bounds=(0.0, 1.0), transform="logit"),
        ParameterSpec(name="positive", kind="soil", bounds=(0.1, 5.0), transform="log"),
        ParameterSpec(name="linear", kind="management", bounds=(-2.0, 2.0), transform="identity"),
    ]


def test_prior_transforms_round_trip_interior_values(specs: list[ParameterSpec]) -> None:
    physical = {"bounded": 0.37, "positive": 1.8, "linear": -0.25}
    unconstrained = transform_to_unconstrained(physical, specs)
    result = transform_to_constrained(unconstrained, specs)

    for name, expected in physical.items():
        assert result[name] == pytest.approx(expected, abs=1e-10)


def test_logit_transform_clamps_closed_boundaries(specs: list[ParameterSpec]) -> None:
    unconstrained = transform_to_unconstrained(
        {"bounded": 0.0, "positive": 0.1000002, "linear": 0.0}, specs
    )
    result = transform_to_constrained(unconstrained, specs)

    assert 0.0 < result["bounded"] < 1.0
    assert result["bounded"] == pytest.approx(1e-7, abs=1e-12)
    assert result["positive"] == pytest.approx(0.1000002, abs=1e-12)


def test_prior_transform_rejects_missing_or_out_of_range_inputs(specs: list[ParameterSpec]) -> None:
    with pytest.raises(ValueError, match="exactly match"):
        transform_to_unconstrained({"bounded": 0.5}, specs)
    with pytest.raises(ValueError, match="inside"):
        transform_to_unconstrained({"bounded": 1.1, "positive": 0.5, "linear": 0.0}, specs)
    with pytest.raises(ValueError, match="outside"):
        transform_to_constrained({"bounded": 0.0, "positive": 20.0, "linear": 0.0}, specs)


def test_prior_hash_is_order_independent_and_configuration_sensitive(specs: list[ParameterSpec]) -> None:
    config = {"region": "Jodhpur", "version": 1}
    digest = compute_prior_hash(specs, config)

    assert len(digest) == 64
    assert digest == compute_prior_hash(list(reversed(specs)), {"version": 1, "region": "Jodhpur"})
    assert digest != compute_prior_hash(specs, {**config, "version": 2})


def test_prior_hash_rejects_non_finite_configuration(specs: list[ParameterSpec]) -> None:
    with pytest.raises(ValueError, match="finite JSON-compatible"):
        compute_prior_hash(specs, {"scale": float("nan")})
