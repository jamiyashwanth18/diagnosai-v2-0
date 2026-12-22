"""Evidence rules that do not depend on claims: uveitis history and patient-reported stiffness."""

from datetime import date

from app.evidence.sources import PATIENT_REPORTED, source_label
from app.rules.pack import Evidence

MIN_UVEITIS_EPISODES = 2


def _item(key: str, label: str, e: Evidence) -> dict:
    return {
        "key": key,
        "label": label,
        "source": e.source,
        "sourceLabel": source_label(e),
        "text": e.text,
        "date": e.when.isoformat() if e.when else None,
    }


def _ordered(items: list[Evidence]) -> list[Evidence]:
    return sorted(items, key=lambda e: (e.when or date.min, e.source))


def top_evidence(evidence: tuple[Evidence, ...]) -> list[dict]:
    live = [e for e in evidence if not e.negated and e.kind in ("condition", "observation")]
    items: list[dict] = []
    uveitis = _ordered([e for e in live if "uveitis" in e.text.lower()])
    if len(uveitis) >= MIN_UVEITIS_EPISODES:
        items.append(_item("uveitis_episodes", f"Uveitis: {len(uveitis)} episodes", uveitis[0]))
        items.extend(_item("uveitis_episode", "Uveitis episode", e) for e in uveitis[1:])
    for e in _ordered([e for e in live if source_label(e) == PATIENT_REPORTED]):
        if "stiffness" in e.text.lower():
            items.append(_item("patient_reported_stiffness", "Back stiffness", e))
    return items
