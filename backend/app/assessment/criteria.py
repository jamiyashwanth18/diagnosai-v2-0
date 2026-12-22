"""Marks each criterion met, not met or missing data.

A criterion is 'not met' only when the records hold data that fails it. When the
data it needs cannot be reached, it is 'missing data', never 'not met'.
"""

from app.assessment.rules import SIGNALS
from app.rules.codes import load_codes, matches
from app.rules.pack import Facts

MET = "met"
NOT_MET = "not_met"
MISSING = "missing_data"

IMAGING_TERMS = ("sacroiliac", "mri", "imaging", "x-ray", "radiograph")
PAIN_KEYS = {"asas", "young_onset", "spartan_chronic_back_pain"}


def _reachable(key: str, facts: Facts) -> bool:
    """True when the records hold data that can settle this criterion."""
    evidence = facts.evidence  # negated records count: they are real data
    lists = load_codes("axspa")["code_lists"]
    if key == "many_providers":
        return True
    if key in PAIN_KEYS:
        return any(matches(lists["back_pain_icd10"], e.code, e.text) for e in evidence)
    if key in ("hla_b27_positive", "spartan_hla_b27"):
        return any(matches(lists["hla_b27_loinc"], e.code, e.text) for e in evidence)
    if key == "spartan_sacroiliitis":
        return any(
            matches(lists["sacroiliitis_icd10"], e.code, e.text)
            or any(t in e.text.lower() for t in IMAGING_TERMS)
            for e in evidence
        )
    if key == "spartan_inflammatory_back_pain":
        key = "inflammatory_back_pain"
    terms = next((t for k, _label, _pts, t in SIGNALS if k == key), None)
    if terms is None:
        return True
    return any(any(t in e.text.lower() for t in terms) for e in evidence)


def criterion_status(key: str, met: bool, facts: Facts) -> str:
    if met:
        return MET
    return NOT_MET if _reachable(key, facts) else MISSING
