"""tests/test_test_index_freshness.py

Verifies that tests/TEST_INDEX.md is up-to-date with the current test suite.
Fails if new tests are added or docstrings modified without re-running tools/gen_test_index.py.
"""

from __future__ import annotations


from tools.gen_test_index import INDEX_PATH, generate_index_content


def test_test_index_is_fresh() -> None:
    assert INDEX_PATH.exists(), "tests/TEST_INDEX.md does not exist"
    current = INDEX_PATH.read_text(encoding="utf-8")
    expected = generate_index_content()
    assert current.strip() == expected.strip(), (
        "tests/TEST_INDEX.md is out of date. "
        "Run 'python tools/gen_test_index.py' to regenerate it."
    )
