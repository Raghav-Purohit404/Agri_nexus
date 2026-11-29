from __future__ import annotations

from farm_twin.coach.confidence import traffic_light
from farm_twin.coach.consent import ConsentLedger
from farm_twin.coach.contracts import NotIdentifiedState
from farm_twin.coach.explain import explain
from farm_twin.coach.i18n import format_area, format_money, t
from farm_twin.coach.offline_queue import OfflineQueue
from farm_twin.coach.questionnaire import (
    build_risk_questions,
    cvar_lambda_from_gamma,
    gamma_from_answers,
    get_situation_questions,
)
from farm_twin.coach.stakeout_pdf import create_stakeout_pdf
from farm_twin.coach.today import build_today


def test_risk_questions_scale_and_more_lottery_choices_reduce_gamma() -> None:
    small = build_risk_questions(annual_farm_income_inr=100_000)
    large = build_risk_questions(annual_farm_income_inr=1_000_000)
    assert len(small) in range(6, 11)
    assert large[0].sure_amount_inr == small[0].sure_amount_inr * 10
    assert len(get_situation_questions()) in range(5, 9)
    risk_averse, _ = gamma_from_answers({q.question_id: "sure" for q in small})
    risk_tolerant, _ = gamma_from_answers({q.question_id: "lottery" for q in small})
    assert risk_averse > risk_tolerant
    assert risk_averse.provenance.source.startswith("ESTIMATED")


def test_unsourced_cvar_table_returns_null_and_placeholder() -> None:
    value, provenance = cvar_lambda_from_gamma(1.0)
    assert value is None
    assert provenance.details["flag"] == "PLACEHOLDER"
    assert provenance.details["needs_verification"] == "true"


def test_today_wraps_values_with_units_uncertainty_provenance() -> None:
    screen = build_today(
        {"cash_available": {"value": 1234, "unit": "INR", "provenance": {"source": "measured"}}},
        plan={"actions": [{"label": "Irrigate", "provenance": {"source": "engine"}}]},
        forecast={"uncertainty": {"water_mm": 2.0}},
        demo=True,
    )
    assert screen.cards
    assert screen.water is not None and screen.water.unit == "mm"
    assert screen.money is not None and screen.money.provenance.source == "measured"
    assert "DEMO" in screen.cards[0].banner


def test_confidence_red_amber_green_rules() -> None:
    assert traffic_light("candidate", 0.9, ["placeholder_crop"])[0] == "red"
    assert traffic_light("candidate", 0.9, [])[0] == "amber"
    assert traffic_light("promoted", 0.9, [])[0] == "green"


def test_explanation_uses_only_supplied_evidence_and_pdf_is_valid() -> None:
    evidence = {"yield_t_ha": {"value": 2.5, "unit": "t/ha"}}
    assert "2.5" in explain("short", evidence)
    assert "yield" not in explain("short", {})
    pdf = create_stakeout_pdf("Plot 1", ["Row spacing: 0.5 m", "Plants: 20"])
    assert pdf.startswith(b"%PDF") and len(pdf) > 0


def test_consent_export_delete_leaves_tombstone() -> None:
    ledger = ConsentLedger()
    ledger.record_consent("u1", purpose="farm advice", granted=True)
    ledger.add_user_data("u1", "diary", {"note": "seeded"})
    assert ledger.export_user_data("u1")["data"]["diary"]["note"] == "seeded"
    ledger.delete_user_data("u1")
    exported = ledger.export_user_data("u1")
    assert exported["data"] == {}
    assert exported["tombstone"]["deleted"] is True


def test_offline_queue_is_idempotent_and_retries() -> None:
    queue = OfflineQueue()
    item = queue.enqueue("diary", {"text": "rain"}, idempotency_key="k1")
    assert queue.enqueue("diary", {"text": "rain"}, idempotency_key="k1").id == item.id
    calls = []
    queue.flush(lambda kind, payload, key: (_ for _ in ()).throw(TimeoutError()))
    assert item.status == "retry"
    queue.flush(lambda kind, payload, key: calls.append((kind, payload, key)))
    assert len(calls) == 1
    assert item.status == "sent" and item.attempts == 2


def test_hindi_falls_back_to_english_and_display_units_convert() -> None:
    assert t("today_default_action", "hi")
    assert t("unknown_translation", "hi") == "unknown_translation"
    assert format_area(800 * 0.09290304, "m2") == "74.32 m²"
    assert format_money(100_000, "lakh") == "₹1.00 lakh"


def test_not_identified_contract() -> None:
    state = NotIdentifiedState(param="root_depth", reason="no observation", suggested_measurement="soil pit")
    assert state.expected_gain is None
