from tools.check_mypy_baseline import count_mypy_errors


def test_mypy_baseline_counts_only_error_diagnostics() -> None:
    output = """farm_twin/core/a.py:1: error: Invalid type [valid-type]
Success: no issues found in 1 source file
farm_twin/core/b.py:2: error: Missing annotation [no-untyped-def]
"""
    assert count_mypy_errors(output) == 2
