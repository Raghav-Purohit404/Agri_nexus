# Lab 21.1 — Chunked, checkpointed and resumable tuple generation

**Goal:** implement a generic exercise for Chapter 21, Chunking, checkpoints, and hashes. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `generate_chunk(start: int, count: int, seed: int) -> tuple[list[dict[str, object]], str]` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

Validate the range; derive a local Generator from the supplied seed; generate rows with stable global indices; serialize canonical JSON; return rows and a SHA-256 content hash.

## Graded hints

Hint 1: hashes depend on a deterministic serialization.
Hint 2: use `json.dumps(rows, sort_keys=True, separators=(',', ':'))`.
Hint 3: local Generator → indexed rows → canonical bytes → SHA-256.


## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/lab21_1_chunked_generation/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py lab21_1_chunked_generation`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: The same range and seed reproduce rows and hash; a different seed changes the hash; adjacent ranges have disjoint indices; invalid ranges fail. The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
