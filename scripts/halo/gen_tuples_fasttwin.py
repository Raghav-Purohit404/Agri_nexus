#!/usr/bin/env python3
"""scripts/halo/gen_tuples_fasttwin.py

PURPOSE:
    Generates 1,000,000 synthetic observation tuples using the FastTwin neural surrogate emulator
    for Phase P1 pre-training of the HALO Set Encoder and Flow Posterior Heads.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.3, Section 7.1; Appendix B (Phase P1).
"""

from __future__ import annotations

import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate 1e6 synthetic training tuples using FastTwin emulator (Phase P1)."
    )
    parser.add_argument("--n-tuples", type=int, default=1_000_000, help="Number of tuples to generate (default: 1e6)")
    parser.add_argument("--out-dir", type=str, default="data/halo/p1_tuples", help="Output directory for HDF5 / Parquet shards")
    parser.add_argument("--batch-size", type=int, default=10_000, help="Batch generation size")
    parser.add_argument("--seed", type=int, default=42, help="RNG seed")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print(f"Generating {args.n_tuples} FastTwin tuples into {args.out_dir} (Batch: {args.batch_size}, Seed: {args.seed})")
    # TODO(you): load trained FastTwin emulator
    # TODO(you): sample (theta, c_z, w) from prior and context distribution
    # TODO(you): predict trajectories via emulator.predict(batch)
    # TODO(you): sample observation tokens via obs_process
    # TODO(you): save compressed shards
    print("Execution complete (stub only).")


if __name__ == "__main__":
    main()
