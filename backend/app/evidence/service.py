"""Top evidence items of a patient, built from stored data (claims not required)."""

from sqlalchemy.orm import Session

from app.evidence.rules import top_evidence
from app.models import Patient
from app.rules.service import build_facts


def patient_top_evidence(db: Session, patient_id: str) -> list[dict]:
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise LookupError(patient_id)
    return top_evidence(build_facts(db, patient).evidence)
