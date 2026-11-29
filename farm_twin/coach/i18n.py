"""farm_twin.coach.i18n

Simple internationalisation helper. Strings are stored in a nested dict.
If a translation is missing for the requested language, the function falls back
to English. If English is also missing, the key itself is returned.
"""

from __future__ import annotations

from typing import Dict

_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "demo_banner": "DEMO MODE (simulated data)",
        "today_title": "Today's Irrigation",
        "today_default_action": "Follow the actions supplied by your farm plan.",
    },
    "hi": {
        "demo_banner": "डेमो मोड (सिम्युलेटेड डेटा)",
        "today_title": "आज की सिंचाई",
        "today_default_action": "खेत की योजना में दिए गए काम करें।",
    },
    # placeholders for other languages
    "mr": {},
    "gu": {},
    "pa": {},
}


def t(key: str, lang: str = "en") -> str:
    """Return the translation for *key* in *lang*.

    Fallback order: requested language → English → key itself.
    """
    if lang in _TRANSLATIONS and key in _TRANSLATIONS[lang]:
        return _TRANSLATIONS[lang][key]
    if key in _TRANSLATIONS.get("en", {}):
        return _TRANSLATIONS["en"][key]
    return key


def format_area(area_m2: float, unit: str = "m2") -> str:
    """Format area at the display boundary using the exact square-foot factor."""
    if area_m2 < 0:
        raise ValueError("area must be non-negative")
    if unit == "sq_ft":
        return f"{area_m2 / 0.09290304:.2f} sq ft"
    if unit == "m2":
        return f"{area_m2:.2f} m²"
    raise ValueError(f"unsupported area unit: {unit}")


def format_money(amount_inr: float, unit: str = "INR") -> str:
    """Format INR values as rupees or lakh at the display boundary."""
    if unit == "INR":
        return f"₹{amount_inr:,.2f}"
    if unit == "lakh":
        return f"₹{amount_inr / 100_000:,.2f} lakh"
    raise ValueError(f"unsupported money unit: {unit}")
