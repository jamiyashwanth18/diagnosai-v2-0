"""Runs the axSpA rules, then lowers the tier when a look-alike pattern is found."""

from sqlalchemy.orm import Session

from app.engine.lookalikes import cap_tier, detect
from app.models import Assessment, Patient
from app.rules.service import assess_patient, build_facts


def assess_with_counter_evidence(db: Session, patient_id: str) -> Assessment:
    """Criteria still show as firing; the tier is capped and the alternative stored."""
    assessment = assess_patient(db, patient_id)
    patient = db.get(Patient, patient_id)
    found = detect(build_facts(db, patient))
    if found is not None:
        assessment.tier = cap_tier(assessment.tier, found.max_tier)
        assessment.alternative = found.alternative
        assessment.counter_evidence = list(found.counter_evidence)
        db.commit()
    return assessment
