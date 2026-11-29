"""Visible confidence status for coach outputs."""

from collections.abc import Sequence


def traffic_light(
    calibration_status: str,
    coverage: float | None,
    flags: Sequence[str],
) -> tuple[str, str]:
    """Return red/amber/green; unvalidated and placeholder warnings stay visible."""
    warning_flags = {flag.lower() for flag in flags}
    if warning_flags & {"placeholder", "placeholder_crop", "unvalidated_model", "unvalidated-model"}:
        return "red", "This result uses a placeholder or unvalidated model."
    if coverage is not None and not 0.80 <= coverage <= 0.97:
        return "red", "Observed interval coverage is outside the supported range."
    if "sub_pixel_plot" in warning_flags or "sub-pixel-plot" in warning_flags:
        return "amber", "The plot is smaller than a satellite pixel; local evidence is limited."
    if calibration_status.lower() in {"promoted", "gate_promoted", "gate-promoted"} and coverage is not None:
        return "green", "The model passed the promotion gate and its coverage is in range."
    return "amber", "This result has not passed the full validation gate."
