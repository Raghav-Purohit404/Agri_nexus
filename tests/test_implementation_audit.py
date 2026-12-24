"""Check the static implementation audit without requiring a database."""
from tools.audit_implementation import audit_task, stub_functions


def test_stubs_ignore_docstrings_and_real_implementations():
    source = '''
def empty():
    """Reserved."""
    raise NotImplementedError("reserved")
def implemented():
    if False:
        raise NotImplementedError
    return 1
'''
    assert stub_functions(source) == ["empty"]


def test_audit_distinguishes_missing_files_and_test_files(tmp_path):
    (tmp_path / "kernel.py").write_text("def pending():\n    raise NotImplementedError\n", encoding="utf8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_kernel.py").write_text("def test_one():\n    assert True\n", encoding="utf8")
    row = audit_task({"id": "X", "status": "PASS1", "coded": True,
                      "key_files": ["kernel.py", "tests/test_kernel.py", "missing.py"]}, tmp_path)
    assert row["missing"] == ["missing.py"]
    assert row["tests"] == ["tests/test_kernel.py"]
    assert row["stubs"] == ["kernel.py:pending"]
