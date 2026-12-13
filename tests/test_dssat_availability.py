from farm_twin.models.crop import dssat_adapter


def test_dssat_smoke_is_not_run_without_binary_and_never_autoswitches(monkeypatch):
    monkeypatch.delenv("DSSAT_EXE", raising=False)
    monkeypatch.setattr(dssat_adapter.shutil, "which", lambda _name: None)
    status = dssat_adapter.locate_executable()
    assert not status.available
    assert "unavailable" in status.reason
    try:
        dssat_adapter.run()
    except RuntimeError as exc:
        assert "unavailable" in str(exc)
    else:
        raise AssertionError("DSSAT without executable must not run")
    check = dssat_adapter.cross_check_yield(3.0, 2.0)
    assert check.disagreement_flag
    assert check.auto_switched is False
