"""Farmer-facing presentation and data-lifecycle helpers."""

from .confidence import traffic_light
from .contracts import NotIdentifiedState
from .explain import explain
from .questionnaire import build_risk_questions, cvar_lambda_from_gamma, gamma_from_answers
from .service import CoachLanguage, FarmCoachService, SituationQuestionnaire, TodayScreenCard, generate_stakeout_summary
from .today import TodayScreen, ValueWithProv, build_today

__all__ = [
    "CoachLanguage",
    "FarmCoachService",
    "NotIdentifiedState",
    "SituationQuestionnaire",
    "TodayScreen",
    "TodayScreenCard",
    "ValueWithProv",
    "build_risk_questions",
    "build_today",
    "cvar_lambda_from_gamma",
    "explain",
    "gamma_from_answers",
    "generate_stakeout_summary",
    "traffic_light",
]
