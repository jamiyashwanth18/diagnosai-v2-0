"""Top evidence items of a patient, built from stored data (claims not required)."""

from sqlalchemy.orm import Session

from app.evidence.rules import top_evidence
from app.models import Patient
from app.rules.service import build_facts


def split_case_evidence(evidence_for: list, evidence_against: list) -> tuple[list, list, bool]:
    """Both sides of the case, each without repeats; the flag is True when nothing argues against."""

    def unique(items: list) -> list:
        seen: set[tuple] = set()
        out = []
        for item in items:
            key = (item.label, item.source)
            if key not in seen:
                seen.add(key)
                out.append(item)
        return out

    against = unique(evidence_against)
    return unique(evidence_for), against, not against


def patient_top_evidence(db: Session, patient_id: str) -> list[dict]:
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise LookupError(patient_id)
    return top_evidence(build_facts(db, patient).evidence)
