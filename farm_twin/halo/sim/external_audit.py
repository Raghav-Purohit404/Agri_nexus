"""farm_twin.halo.sim.external_audit

PURPOSE:
    Out-of-process simulation runner for WOFOST (PCSE) and DSSAT.
    Maintains a strict process boundary (subprocess or Docker container)
    to prevent EUPL / copyleft contamination of the core MIT/Apache codebase (Rule R7).

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.4 (Cross-simulator audit).
    - Farm Digital Twin Master Technical Reference: Section 2.5 (Fidelity levels).

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.halo.types (ParameterSpec), farm_twin.halo.discrepancy (CrossSimulatorAudit)
    - Downstream: farm_twin.calibration.promotion_gate

MILESTONE: M4 (Cross-Simulator Audit)

WHAT TO CODE:
    1. run_wofost_subprocess(crop_params: dict[str, float], weather_file: str, soil_file: str) -> dict[str, Any]
       Executes PCSE / WOFOST strictly out-of-process via CLI subprocess call.
    2. run_dssat_container(crop_params: dict[str, float], experiment_dir: str) -> dict[str, Any]
       Executes DSSAT crop system model inside isolated Docker container.
    3. parse_external_simulation_output(output_path: str, format_type: str = "wofost") -> dict[str, Any]
       Parses external simulation CSV/text file into standardized trajectory format.
"""

from __future__ import annotations

from typing import Any


def run_wofost_subprocess(
    crop_params: dict[str, float],
    weather_file: str,
    soil_file: str,
) -> dict[str, Any]:
    """PURPOSE: Execute PCSE/WOFOST simulation out-of-process via subprocess CLI.
    ARGS:
        crop_params: dictionary of parameter overrides.
        weather_file: path to weather input file.
        soil_file: path to soil parameter file.
    RETURNS:
        standardized trajectory dictionary.
    STEPS:
        1 Serialize parameters to a temporary YAML/JSON configuration.
        2 Execute `python -m pcse_cli ...` as a distinct subprocess.
        3 Parse stdout / generated output CSV.
        4 Return trajectory dictionary.
    NOTES:
        DO NOT import pcse directly in this file; doing so would violate license rule R7 (EUPL).
    SPEC:
        HALO Section 5.4; Rule R7 (Licences).
    TEST:
        tests/halo/test_benchmarks.py::test_external_wofost_boundary
        VARS:
            theta: parameter vector; y: observations; x: state features.
        EQUATIONS:
            NEEDS_SPEC_LOOKUP: run_wofost_subprocess formulation.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
    """
    # TODO(you): step 1: write config to temp file
    # TODO(you): step 2: execute subprocess CLI
    # TODO(you): step 3: parse results and return
    raise NotImplementedError("HALO:sim.external_audit.run_wofost_subprocess: see docstring")


def run_dssat_container(
    crop_params: dict[str, float],
    experiment_dir: str,
) -> dict[str, Any]:
    """PURPOSE: Execute DSSAT cropping system model inside an isolated container.
    ARGS:
        crop_params: parameter overrides.
        experiment_dir: directory containing DSSAT input files (FILEX, Weather, Soil).
    RETURNS:
        standardized trajectory dictionary.
    STEPS:
        1 Write parameters into DSSAT experiment files.
        2 Run `docker run ... dssat-csm ...`.
        3 Read and parse PlantGro.OUT and Summary.OUT files.
        4 Return trajectory dict.
    SPEC:
        HALO Section 5.4; Master Ref Section 7.
        VARS:
            theta: parameter vector; y: observations; x: state features.
        EQUATIONS:
            NEEDS_SPEC_LOOKUP: run_dssat_container formulation.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
        TEST:
            tests/halo/test_benchmarks.py
    """
    # TODO(you): step 1: prepare DSSAT input files
    # TODO(you): step 2: run containerized DSSAT executable
    # TODO(you): step 3: parse output files
    raise NotImplementedError("HALO:sim.external_audit.run_dssat_container: see docstring")


def parse_external_simulation_output(
    output_path: str,
    format_type: str = "wofost",
) -> dict[str, Any]:
    """PURPOSE: Standardize third-party simulator outputs into common trajectory schema.
    ARGS:
        output_path: path to simulation output file.
        format_type: "wofost" or "dssat".
    RETURNS:
        standardized dict with 'canopy_cover', 'biomass', 'dry_yield'.
        VARS:
            theta: parameter vector; y: observations; x: state features.
        EQUATIONS:
            NEEDS_SPEC_LOOKUP: parse_external_simulation_output formulation.
        STEPS:
            1 Validate inputs.
            2 Execute forward transformation.
            3 Return result.
        CONFIG:
            HaloConfig
        SPEC:
            HALO Technical Model Specification.
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
        TEST:
            tests/halo/test_benchmarks.py
    """
    # TODO(you): parse tabular simulation output
    raise NotImplementedError("HALO:sim.external_audit.parse_external_simulation_output: see docstring")
