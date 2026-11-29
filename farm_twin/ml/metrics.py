"""Evaluation metrics for stand counts and emergence."""

from __future__ import annotations


def relative_count_error(predicted: float, actual: float) -> float | None:
    """Return absolute relative count error; zero actual leaves the ratio undefined."""
    if actual < 0 or predicted < 0:
        raise ValueError("plant counts cannot be negative")
    if actual == 0:
        return 0.0 if predicted == 0 else None
    return abs(predicted - actual) / actual


def emergence_error_pp(predicted_percent: float, actual_percent: float) -> float:
    """Absolute emergence error in percentage points."""
    if not 0 <= predicted_percent <= 100 or not 0 <= actual_percent <= 100:
        raise ValueError("emergence percentages must be between 0 and 100")
    return abs(predicted_percent - actual_percent)
