import pytest

from farm_twin.models.crop.selection import resolve_crop_engine_id


def test_reference_engine_is_the_default_and_can_be_selected_explicitly() -> None:
    assert resolve_crop_engine_id(environ={}) == "aquacrop_ospy"
    assert resolve_crop_engine_id("aquacrop_ospy", environ={}) == "aquacrop_ospy"


def test_native_engine_requires_explicit_experimental_gate_and_selection() -> None:
    with pytest.raises(ValueError, match="experimental gate"):
        resolve_crop_engine_id("aquacrop_native", environ={})
    assert resolve_crop_engine_id(
        "aquacrop_native", environ={"FARM_TWIN_ALLOW_EXPERIMENTAL_NATIVE_ENGINE": "true"}
    ) == "aquacrop_native"


def test_unknown_engine_is_rejected_without_fallback() -> None:
    with pytest.raises(ValueError, match="unsupported crop engine"):
        resolve_crop_engine_id("unknown", environ={})
