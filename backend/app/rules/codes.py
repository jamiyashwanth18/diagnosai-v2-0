"""Loader for the clinical code lists. The lists live in a data file, not in logic."""

import json
from functools import lru_cache
from pathlib import Path

CODES_DIR = Path(__file__).resolve().parent.parent / "data" / "codes"
PENDING_LABEL = "pending clinical review"


@lru_cache
def load_codes(condition: str = "axspa") -> dict:
    data = json.loads((CODES_DIR / f"{condition}_codes.json").read_text(encoding="utf-8"))
    for name, code_list in data["code_lists"].items():
        if code_list.get("review_status") != PENDING_LABEL:
            raise ValueError(f"code list {name} lacks the '{PENDING_LABEL}' label")
    return data


def matches(code_list: dict, code: str | None, text: str | None) -> bool:
    """True when the code is in the list or the text holds one of its terms."""
    if code and code in code_list["codes"]:
        return True
    lowered = (text or "").lower()
    return any(term in lowered for term in code_list["text_terms"])
