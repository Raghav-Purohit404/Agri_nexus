#!/usr/bin/env python3
"""scripts/halo/gen_tuples_true_sim.py

PURPOSE:
    Generates 100,000 synthetic observation tuples using the true biophysical simulator
    (AquaCrop-OSPy 3.1.2) with injected structural discrepancy delta (Phase P2 fine-tuning).
    Estimated run time: ~7 CPU-hours single core; ~45 minutes across 10 cores.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.3, Section 7.1; Appendix B (Phase P2).
"""

from __future__ import annotations

import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate 1e5 true simulator training tuples with structural discrepancy (Phase P2)."
    )
    parser.add_argument("--n-tuples", type=int, default=100_000, help="Number of tuples to simulate (default: 1e5)")
    parser.add_argument("--out-dir", type=str, default="data/halo/p2_tuples", help="Output directory")
    parser.add_argument("--cores", type=int, default=10, help="Parallel worker cores (default: 10)")
    parser.add_argument("--seed", type=int, default=1337, help="RNG seed")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print(f"Simulating {args.n_tuples} tuples across {args.cores} cores into {args.out_dir} (Seed: {args.seed})")
    # TODO(you): launch parallel AquaCrop batch runner via aquacrop_wrapper.py
    # TODO(you): sample and apply structural discrepancy delta ~ p(delta)
    # TODO(you): pass trajectories through obs_process simulator
    # TODO(you): record simulator hash and commit
    print("Execution complete (stub only).")


if __name__ == "__main__":
    main()
