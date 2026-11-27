"""tests/test_coach.py

Tests for Wave 5B Farm Coach vernacular workflow:
- English & Hindi (vernacular) Today screen generation
- Production mode rejects missing live state (never falls back to fixtures)
- Demo mode explicitly banners demo_mode=True
- Stake-out sheet generation
"""

from __future__ import annotations

import pytest

from farm_twin.coach.service import (
    CoachLanguage,
    FarmCoachService,
    SituationQuestionnaire,
    generate_stakeout_summary,
)


def test_coach_today_screen_vernacular_and_demo_guard() -> None:
    """FarmCoachService renders EN/HI Today screen, banners demo mode, and refuses silent fallback."""
    svc = FarmCoachService()
    q = SituationQuestionnaire(
        farmer_name="Ramesh",
        language=CoachLanguage.HI,
        water_source="borewell",
        soil_type="sandy_loam",
        budget_inr=25000.0,
    )

    with pytest.raises(ValueError, match="live plot state"):
        svc.build_today_screen(q, live_state=None, demo=False)

    demo_cards = svc.build_today_screen(q, live_state=None, demo=True)
    assert len(demo_cards) >= 1
    assert all(c.demo_mode is True for c in demo_cards)
    assert "डेमो" in demo_cards[0].banner or "DEMO" in demo_cards[0].banner

    live_cards = svc.build_today_screen(
        q,
        live_state={"dr_fraction": 0.45, "next_irrigation_mm": 18.0, "crop_id": "wheat"},
        demo=False,
    )
    assert len(live_cards) >= 1
    assert all(c.demo_mode is False for c in live_cards)
    assert "18" in live_cards[0].summary


def test_coach_stakeout_summary() -> None:
    """generate_stakeout_summary formats stake-out dimensions in feet/metres."""
    sheet = generate_stakeout_summary(
        plot_name="Plot 1",
        crop_id="pearl_millet",
        row_spacing_m=0.45,
        plant_spacing_m=0.15,
        n_rows=13,
        plants_per_row=80,
    )
    assert "Plot 1" in sheet
    assert "pearl_millet" in sheet
    assert "1040" in sheet
