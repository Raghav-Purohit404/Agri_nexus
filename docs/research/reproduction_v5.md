# V5 continuation

The V5 increment is incomplete. See requirements_v5.json and execution_progress_v5.md for the scoped inventory and evidence.

## Next work

1. Diagnose the full-suite stalls using pytest -vv -x and isolate the first failing test.
2. Implement durable study work units and recovery with real database integration tests.
3. Complete consent enforcement, ingestion review, study workspaces and scientific comparisons.
4. Run independent historical and field evaluations when datasets and locked protocols exist.
5. Extend the inventory to cover every requested milestone before calculating programme-wide completion.

## Commands

From the repository root, use .venv311/Scripts/python.exe -m pytest -vv -x --tb=short for diagnosis.

Run .venv311/Scripts/python.exe -m farm_twin.research.experiments.run --study FT01 --mode development --output artifacts/research/v5. Substitute FT02, FT03 or FT04 as needed.

Run .venv311/Scripts/python.exe tools/build_v5_inventory.py to regenerate the scoped inventory. Run .venv311/Scripts/python.exe tools/render_research_v5.py to render the report.
