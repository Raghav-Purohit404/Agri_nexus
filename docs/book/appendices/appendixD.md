# Appendix D — Command and review cheat sheet

## Reproducible command patterns

Run Python commands from the repository root and select the intended Python 3.11 environment explicitly when multiple interpreters are installed. `python -m pytest` uses the interpreter named by `python`; verify it with `python --version` and `python -c "import sys; print(sys.executable)"`. PowerShell commands below are examples; paths and service availability may differ by workstation.

```powershell path=docs/book/appendices/appendixD.md illustrative
python -m pytest -q tests/test_water_balance.py
python -m pytest -q tests/test_crop_golden.py -k wheat
python tools/book_lint.py docs/book/chapters/20_halo_file_by_file.md
python tools/book_labs_check.py lab20_m0_prior_observation
python tools/book_halo_sigs.py
python tools/build_book.py --volume all
```

## Data and debugging workflow

Start with a small named fixture, record its hash and expected units, then run the narrow test before a full suite. Use `git diff --check` for whitespace, `git status --short` before committing, and inspect generated reports before presenting a number. For PostGIS-backed tests, ensure the documented compose service is healthy; do not replace the database with a mock when the test's purpose is spatial or persistence integration. When an optional provider is unavailable, preserve an explicit unavailable status rather than fabricating a response.

## Version-control commands

`git log --oneline --decorate -20` shows recent summaries; `git show --stat <hash>` lists a commit's changed files; `git diff <base>..<head> -- path` compares a focused file; `git status --short` identifies uncommitted changes. Do not publish secrets from history or generated environment files. Reproducible builds should state the code commit, input hashes, random seeds and tool versions.

## Model review checklist

For an equation, verify units and limiting cases. For a stochastic routine, supply a local Generator and test repeatability without asserting a guessed sample. For a spatial operation, state CRS and area support. For an optimizer, test feasibility and objective independently. For every scientific result, label whether it is unit tested, integrated, validated against a golden fixture, or externally/experimentally validated. These labels describe different evidence and should never be compressed into one generic PASS.

## Release record template

Use this compact review before publishing a simulation result or changing a model release. Record the repository commit, working-tree state, Python version, dependency lock identity, operating system, and exact command. Identify each input bundle by a stable hash and describe its provenance category. Keep measured observations, imported records, estimates, missing values and model predictions distinguishable; include source timestamps and uncertainty where applicable. A reproducible run is one for which another maintainer can reconstruct the same inputs and configuration, not merely rerun a command against changing live data.

For a deterministic calculation, record parameter and model versions, unit conventions, boundary conditions, random seed derivation if any, and output artifact hashes. For a stochastic model, record the generator algorithm and state policy, not only one integer seed. Include attempted, completed, failed and excluded case counts. Explain exclusions before presenting a metric. If the calculation uses a golden fixture, name the fixture and state that agreement checks regression against that reference rather than field validity. If it uses external evidence, identify the validation population and whether the evaluation was independent of calibration.

Review the result by its claim type. A code claim needs a source location and tests. An integration claim needs evidence that the connected components exchanged the intended typed values. A scientific validation claim needs an external reference dataset, a defined target domain, an appropriate split and an uncertainty statement. An operational claim needs measured behavior under the described environment. Do not let one category stand in for another. A passing test suite can coexist with an unvalidated crop response or an unavailable provider.

### Pre-release checklist

- [ ] The published result has a versioned input manifest and reproducible command.
- [ ] Every value has an explicit provenance and unit; unknown values remain missing.
- [ ] Prices, tariffs and subsidies come from configurable, cited assumptions.
- [ ] Actual and simulated financial records remain separate.
- [ ] Physical balances and domain constraints are tested at the declared boundary.
- [ ] Unvalidated modules expose a warning that cannot be hidden by presentation logic.
- [ ] Calibration and test data are separated by independent season or field as required.
- [ ] The result states failures, exclusions and uncertainty rather than only a point estimate.
- [ ] Any external provider status and licence obligations are current and recorded.
- [ ] Database-backed claims were exercised against the supported database service.
- [ ] The test, type, lint and build commands actually ran on the release candidate.
- [ ] A second reviewer can trace each key number to its source artifact.

This list is a prompt for evidence collection, not a certification scheme. A checked box means that the corresponding artifact was reviewed and linked in the release notes. It does not mean that the model is generally valid or appropriate for every farm. Preserve the completed record with the release so that later changes can be compared against a known baseline.
