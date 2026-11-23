#!/usr/bin/env python3
"""scripts/halo/run_c2st_vs_mcmc.py

PURPOSE:
    Runs Classifier 2-Sample Test (C2ST) comparing amortized flow posterior draws
    against converged MCMC reference chains (>= 32 walkers, >= 2000 steps, Rhat < 1.05)
    to verify posterior fidelity (Benchmark B2). Target: C2ST accuracy <= 0.60.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.7, Section 8 (Benchmark B2).
"""

from __future__ import annotations

import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Classifier 2-Sample Test (C2ST) comparing HALO flow vs gold-standard MCMC."
    )
    parser.add_argument("--checkpoint", type=str, required=True, help="Path to HALO model checkpoint")
    parser.add_argument("--mcmc-chains", type=str, required=True, help="Path to reference MCMC chains file")
    parser.add_argument("--n-samples", type=int, default=5000, help="Number of posterior samples to compare")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print(f"Running C2ST comparison on {args.checkpoint} against {args.mcmc_chains} (N={args.n_samples})")
    # TODO(you): sample N draws from amortized model
    # TODO(you): load N draws from reference MCMC
    # TODO(you): call compute_c2st and report classification accuracy
    print("Execution complete (stub only).")


if __name__ == "__main__":
    main()
