"""Look-alike patterns that weigh against axSpA: each names an alternative and its counter-evidence.

Terms and thresholds are pending clinical review.
"""

from dataclasses import dataclass

from app.rules.pack import Evidence, Facts

MANY_VISITS = 5
TIER_ORDER = ("low", "medium", "high")  # the axSpA pack's tier words; "medium" shows as Moderate


@dataclass(frozen=True)
class LookAlike:
    alternative: str
    max_tier: str
    counter_evidence: tuple[dict, ...]


def _item(label: str, e: Evidence) -> dict:
    return {"label": label, "source": e.source, "text": e.text}


def _first(live: list[Evidence], *terms: str) -> Evidence | None:
    for e in live:
        low = e.text.lower()
        if all(t in low for t in terms):
            return e
    return None


def _normal_lab(live: list[Evidence], lab: str) -> Evidence | None:
    for e in live:
        low = e.text.lower()
        if lab in low and "normal" in low and "abnormal" not in low:
            return e
    return None


def osteitis_condensans(facts: Facts) -> LookAlike | None:
    live = [e for e in facts.evidence if not e.negated]
    postpartum = _first(live, "postpartum")
    sclerosis = next(
        (
            e
            for e in live
            if e.kind == "finding"
            and "sclerosis" in e.text.lower()
            and "iliac" in e.text.lower()
            and "only" in e.text.lower()
        ),
        None,
    )
    crp = _normal_lab(live, "crp")
    if not (postpartum and sclerosis and crp) or _first(live, "erosion"):
        return None
    absent = next((e for e in facts.evidence if e.negated and "erosion" in e.text.lower()), None)
    return LookAlike(
        "pattern consistent with osteitis condensans ilii",
        "medium",
        (
            _item("Postpartum onset", postpartum),
            _item("Sclerosis on the iliac side only", sclerosis),
            _item("No erosions", absent or sclerosis),
            _item("Normal CRP", crp),
        ),
    )


def fibromyalgia(facts: Facts) -> LookAlike | None:
    live = [e for e in facts.evidence if not e.negated]
    pain = _first(live, "widespread pain")
    sleep = _first(live, "poor sleep")
    claims = [e for e in live if e.kind == "claim"]
    labs = _normal_lab(live, "lab") or _normal_lab(live, "crp")
    nsaid = next(
        (
            e
            for e in live
            if "nsaid" in e.text.lower()
            and any(t in e.text.lower() for t in ("poor", "no response", "inadequate"))
        ),
        None,
    )
    if not (pain and sleep and labs and nsaid) or len(claims) < MANY_VISITS:
        return None
    return LookAlike(
        "pattern consistent with fibromyalgia",
        "medium",
        (
            _item("Widespread pain", pain),
            _item("Poor sleep", sleep),
            _item(f"{len(claims)} visits", claims[0]),
            _item("Normal labs", labs),
            _item("Poor NSAID response", nsaid),
        ),
    )


def detect(facts: Facts) -> LookAlike | None:
    """The first look-alike pattern found, or None."""
    return osteitis_condensans(facts) or fibromyalgia(facts)


def cap_tier(tier: str, max_tier: str) -> str:
    return tier if TIER_ORDER.index(tier) <= TIER_ORDER.index(max_tier) else max_tier
