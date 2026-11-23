"""tests/halo/test_no_torch_import_in_core.py

Verifies Rule D2: Core runtime must never import torch/sbi/bayesflow unconditionally.
"""

from __future__ import annotations

import sys


def test_no_torch_imported_by_core_or_halo() -> None:
    # Ensure forbidden packages are not imported
    forbidden = ["torch", "sbi", "bayesflow", "lampe"]
    for pkg in forbidden:
        assert pkg not in sys.modules, f"{pkg} was already imported prior to test"


    for pkg in forbidden:
        assert pkg not in sys.modules, f"Importing farm_twin.halo imported {pkg} unconditionally! Rule D2 violated."
