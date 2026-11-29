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
    },
    "hi": {
        "demo_banner": "डेमो मोड (सिम्युलेटेड डेटा)",
        "today_title": "आज की सिंचाई",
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
