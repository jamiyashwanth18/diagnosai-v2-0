"""Risk tier rules: weighted signals add up to High, Moderate or Low.

Clinician-facing only. Thresholds and terms are pending clinical review.
"""

from dataclasses import dataclass
from datetime import date

from app.assessment.needs import INSUFFICIENT
from app.rules.pack import Evidence, Facts

MIN_HISTORY_DAYS = 365

HIGH_AT = 6
MODERATE_AT = 3
YOUNG_ONSET_BELOW = 45
MANY_PROVIDERS = 4

BACK_PAIN = ("back pain",)
# key, label, points, text terms
SIGNALS: tuple[tuple[str, str, int, tuple[str, ...]], ...] = (
    ("inflammatory_back_pain", "Inflammatory back pain", 2, ("inflammatory back pain",)),
    ("uveitis", "Uveitis", 2, ("uveitis",)),
    ("morning_stiffness", "Stiffness", 1, ("stiffness",)),
    ("nsaid_response", "Response to NSAIDs", 1, ("nsaid",)),
    ("family_psoriasis", "Family history of psoriasis", 1, ("psoriasis",)),
    (
        "other_labels",
        "Labeled with another diagnosis (fibromyalgia or anxiety)",
        1,
        ("fibromyalgia", "anxiety"),
    ),
)


@dataclass(frozen=True)
class Reason:
    key: str
    label: str
    met: bool
    points: int
    cited: tuple[dict, ...] = ()


def _cite(e: Evidence) -> dict:
    return {
        "source": e.source,
        "kind": e.kind,
        "code": e.code,
        "text": e.text,
        "date": e.when.isoformat() if e.when else None,
    }


def _hits(live: list[Evidence], terms: tuple[str, ...]) -> list[Evidence]:
    return [e for e in live if any(t in e.text.lower() for t in terms)]


def _age(born: date, on: date) -> int:
    return on.year - born.year - ((on.month, on.day) < (born.month, born.day))


def _too_short(facts: Facts) -> bool:
    """True when the reachable records cover under a year (dated evidence first to last)."""
    dated = [e.when for e in facts.evidence if e.when]
    return bool(dated) and (max(dated) - min(dated)).days < MIN_HISTORY_DAYS


def score(facts: Facts, provider_count: int) -> tuple[str, tuple[Reason, ...]]:
    live = [e for e in facts.evidence if not e.negated]
    reasons: list[Reason] = []

    pain = sorted((e for e in _hits(live, BACK_PAIN) if e.when), key=lambda e: (e.when, e.source))
    young = bool(
        pain and facts.birth_date and _age(facts.birth_date, pain[0].when) < YOUNG_ONSET_BELOW
    )
    reasons.append(
        Reason(
            "young_onset",
            f"Back pain started before age {YOUNG_ONSET_BELOW}",
            young,
            2 if young else 0,
            (_cite(pain[0]),) if young else (),
        )
    )

    hla = _hits(live, ("hla-b27",))
    positive = [e for e in hla if "negative" not in e.text.lower()]
    reasons.append(
        Reason(
            "hla_b27_positive",
            "HLA-B27 positive",
            bool(positive),
            2 if positive else 0,
            (_cite(positive[0]),) if positive else (),
        )
    )

    for key, label, points, terms in SIGNALS:
        hits = _hits(live, terms)
        reasons.append(
            Reason(key, label, bool(hits), points if hits else 0, (_cite(hits[0]),) if hits else ())
        )

    many = provider_count >= MANY_PROVIDERS
    reasons.append(
        Reason(
            "many_providers",
            f"Seen by {MANY_PROVIDERS} or more providers",
            many,
            1 if many else 0,
        )
    )

    total = sum(r.points for r in reasons)
    tier = "High" if total >= HIGH_AT else "Moderate" if total >= MODERATE_AT else "Low"
    if tier == "Low" and _too_short(facts):
        tier = INSUFFICIENT
    return tier, tuple(reasons)
