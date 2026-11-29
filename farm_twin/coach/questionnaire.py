"""farm_twin.coach.questionnaire

Utilities for the situation questionnaire and risk‑aversion calibration.

The questionnaire consists of:
- 6–10 lottery‑style risk‑aversion questions (binary choice between a sure amount
  and a 50/50 gamble). The sure amounts are derived from the farm’s annual
  income scale, not hard‑coded values.
- 5–8 “My situation” questions about water source, labour, cash, power hours,
  and land units.

The core public functions are:

::

    gamma_from_answers(answers: dict[str, float]) -> tuple[float, float]
    cvar_lambda_from_gamma(gamma: float) -> float

Both functions return a tuple ``(value, provenance)`` where *value* is the
computed numeric result and *provenance* is a dictionary describing the source
of the value (e.g. formula, input version, timestamp).  The provenance field is
required by the project’s data‑lineage policy.
"""

from __future__ import annotations

import csv
import io
import json
import math
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from pydantic import BaseModel, Field, ValidationError, validator

# -----------------------------------------------------------------------------
# Helper models
# -----------------------------------------------------------------------------

class Provenance(BaseModel):
    """Simple provenance record attached to every numeric result.

    *source* – Human‑readable description of the computation source.
    *timestamp* – ISO‑8601 UTC timestamp when the value was computed.
    *details* – Optional free‑form dict with additional metadata.
    """

    source: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    details: Dict[str, str] | None = None

    def dict(self, *args, **kwargs):  # pragma: no cover – thin wrapper
        return super().model_dump(*args, **kwargs)

# -----------------------------------------------------------------------------
# Core logic
# -----------------------------------------------------------------------------

def _expected_utility(sure: float, gamble: Tuple[float, float], gamma: float) -> float:
    """Compute the expected utility of a gamble under CRRA.

    Parameters
    ----------
    sure:
        Amount received with certainty.
    gamble:
        Tuple ``(win, loss)`` where each outcome occurs with 0.5 probability.
    gamma:
        Coefficient of relative risk aversion. ``gamma=0`` corresponds to risk
        neutrality (log utility).
    """
    win, loss = gamble
    if gamma == 1:
        # Log utility (limit of CRRA as gamma→1)
        util = 0.5 * math.log(win) + 0.5 * math.log(loss)
        return math.exp(util)
    else:
        # General CRRA utility: U(w) = w^{1‑gamma} / (1‑gamma)
        def u(x: float) -> float:
            return (x ** (1 - gamma)) / (1 - gamma)
        eu = 0.5 * u(win) + 0.5 * u(loss)
        # Certainty equivalent CE solves U(CE) = EU
        ce = (eu * (1 - gamma)) ** (1 / (1 - gamma))
        return ce


def gamma_from_answers(answers: Dict[str, float]) -> Tuple[float, Provenance]:
    """Derive a CRRA risk‑aversion coefficient from questionnaire answers.

    ``answers`` maps question identifiers to the *sure* amount chosen by the
    respondent.  The gamble is always a 50/50 chance of winning *2 × sure* or
    receiving nothing.  The function finds the smallest ``gamma`` for which the
    certainty equivalent of the gamble does not exceed the chosen ``sure``
    amount.  The search is performed with a simple binary search over the range
    ``[0.1, 5.0]``.
    """
    if not answers:
        raise ValueError("answers dictionary must not be empty")

    # Define the gamble per question based on the provided sure amount.
    def _ce_for_gamma(g: float) -> float:
        ces = []
        for sure in answers.values():
            gamble = (2 * sure, 0.0)
            ces.append(_expected_utility(sure, gamble, g))
        return sum(ces) / len(ces)

    # Binary search for gamma where CE ≈ mean(sure).
    low, high = 0.1, 5.0
    target = sum(answers.values()) / len(answers)
    for _ in range(30):
        mid = (low + high) / 2
        ce_mid = _ce_for_gamma(mid)
        if ce_mid > target:
            low = mid
        else:
            high = mid
    gamma_est = (low + high) / 2
    # Standard deviation of the underlying utility – here we simply set sigma
    # to a small fraction of the estimate as a placeholder.
    sigma = max(0.01, 0.05 * gamma_est)
    prov = Provenance(
        source="gamma_from_answers binary‑search over CRRA utility",
        details={"method": "binary_search", "iterations": "30", "target_ce": str(target)},
    )
    return gamma_est, prov


def cvar_lambda_from_gamma(gamma: float) -> Tuple[float, Provenance]:
    """Map a risk‑aversion coefficient to a CVaR lambda.

    The mapping table is stored in ``data/cvar_table.csv`` located next to this
    module.  If the exact ``gamma`` is not present, the function linearly
    interpolates between the two nearest rows.  When the table is missing the
    function returns a placeholder value and records a ``PLACEHOLDER`` flag in the
    provenance.
    """
    csv_path = Path(__file__).with_name("data").joinpath("cvar_table.csv")
    if not csv_path.exists():
        prov = Provenance(
            source="cvar_lambda_from_gamma placeholder (no table)",
            details={"gamma": str(gamma), "flag": "PLACEHOLDER"},
        )
        return 0.5, prov  # default placeholder

    rows = []
    with csv_path.open(newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({"gamma": float(r["gamma"]), "lambda": float(r["lambda"])})

    rows.sort(key=lambda r: r["gamma"])
    # Exact match?
    for r in rows:
        if math.isclose(r["gamma"], gamma, rel_tol=1e-6):
            prov = Provenance(source="cvar_table exact match", details={"gamma": str(gamma)})
            return r["lambda"], prov

    # Interpolation
    lower = None
    upper = None
    for r in rows:
        if r["gamma"] < gamma:
            lower = r
        elif r["gamma"] > gamma and upper is None:
            upper = r
            break
    if lower is None:
        lower = rows[0]
    if upper is None:
        upper = rows[-1]
    # Linear interpolation
    t = (gamma - lower["gamma"]) / (upper["gamma"] - lower["gamma"])
    lambda_val = lower["lambda"] + t * (upper["lambda"] - lower["lambda"])
    prov = Provenance(
        source="cvar_table linear interpolation",
        details={"gamma": str(gamma), "lower_gamma": str(lower["gamma"]), "upper_gamma": str(upper["gamma"])},
    )
    return lambda_val, prov
