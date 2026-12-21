"""Rule set that picks key wording out of imaging reports and notes."""

import re
from dataclasses import dataclass

RULES = {
    "sacroiliitis": ("Sacroiliitis", re.compile(r"sacro-?iliitis", re.I)),
    "sclerosis": ("Sclerosis", re.compile(r"sclerosis|sclerotic", re.I)),
    "edema": ("Edema", re.compile(r"o?edema", re.I)),
    "erosions": ("Erosions", re.compile(r"erosions?|erosive", re.I)),
}
LATERALITY_TERMS = {"sclerosis", "edema"}

_NEGATION = r"(?:\bno\b|\bwithout\b|\babsence of\b|\bnegative for\b|\bnot\b)"
_ILIAC_ONLY = re.compile(
    r"\biliac[- ]?(?:side[d]?)?\s+(?:side\s+)?only\b|\bonly\b[^.]{0,20}\biliac", re.I
)
_ILIAC = re.compile(r"\biliac\b", re.I)


@dataclass(frozen=True)
class Match:
    code: str
    label: str
    negated: bool
    laterality: str | None
    snippet: str


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.;!?])\s+|\n+", text) if s.strip()]


def match_text(text: str) -> list[Match]:
    found: dict[tuple[str, bool], Match] = {}
    for sentence in _sentences(text):
        for code, (label, pattern) in RULES.items():
            for m in pattern.finditer(sentence):
                before = sentence[: m.start()]
                negated = bool(re.search(_NEGATION + r"(?:\s+[\w-]+){0,2}\s*$", before, re.I))
                laterality = None
                if not negated and code in LATERALITY_TERMS:
                    if _ILIAC_ONLY.search(sentence):
                        laterality = "iliac_only"
                    elif _ILIAC.search(sentence):
                        laterality = "iliac"
                found.setdefault(
                    (code, negated), Match(code, label, negated, laterality, sentence[:500])
                )
    return list(found.values())
