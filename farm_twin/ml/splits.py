"""Blocked image splits held out by both date and field."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date
from typing import Any


def split_by_date_field(
    records: Iterable[Mapping[str, Any]],
    *,
    heldout_dates: set[date],
    heldout_fields: set[str],
) -> tuple[list[Mapping[str, Any]], list[Mapping[str, Any]]]:
    """Hold out only images from selected fields in selected date blocks.

    Records overlapping only one held-out dimension are dropped from both splits,
    preventing field or temporal leakage.
    """
    if not heldout_dates or not heldout_fields:
        raise ValueError("both heldout_dates and heldout_fields are required")
    training: list[Mapping[str, Any]] = []
    testing: list[Mapping[str, Any]] = []
    for row in records:
        if "date" not in row or "field_id" not in row:
            raise ValueError("each image record requires date and field_id")
        is_date_holdout = row["date"] in heldout_dates
        is_field_holdout = row["field_id"] in heldout_fields
        if is_date_holdout and is_field_holdout:
            testing.append(row)
        elif not is_date_holdout and not is_field_holdout:
            training.append(row)
    assert_no_split_leakage(training, testing)
    return training, testing


def assert_no_split_leakage(training: Iterable[Mapping[str, Any]], testing: Iterable[Mapping[str, Any]]) -> None:
    train_rows, test_rows = list(training), list(testing)
    train_ids = {row.get("id") for row in train_rows if row.get("id") is not None}
    test_ids = {row.get("id") for row in test_rows if row.get("id") is not None}
    if train_ids & test_ids:
        raise ValueError("image ids overlap across splits")
    if {row["date"] for row in train_rows} & {row["date"] for row in test_rows}:
        raise ValueError("date leakage across splits")
    if {row["field_id"] for row in train_rows} & {row["field_id"] for row in test_rows}:
        raise ValueError("field leakage across splits")
