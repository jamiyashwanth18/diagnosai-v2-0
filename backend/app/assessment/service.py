"""Scores a patient and stores the tier with the reasons behind it."""

from uuid import uuid4

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.assessment.rules import score
from app.models import Assessment, ClaimLine, CriterionResult, Patient
from app.rules.service import build_facts

PACK = "risk_tier"


def assess_risk_tier(db: Session, patient_id: str) -> Assessment:
    """Replace the patient's stored risk tier with a fresh one; reasons are criterion results."""
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise LookupError(patient_id)
    providers = db.scalars(
        select(ClaimLine.provider).where(
            ClaimLine.patient_id == patient_id, ClaimLine.provider.is_not(None)
        )
    ).all()
    tier, reasons = score(build_facts(db, patient), len(set(providers)))
    old = db.scalars(
        select(Assessment.id).where(Assessment.patient_id == patient_id, Assessment.pack == PACK)
    ).all()
    if old:
        db.execute(delete(CriterionResult).where(CriterionResult.assessment_id.in_(old)))
        db.execute(delete(Assessment).where(Assessment.id.in_(old)))
    assessment = Assessment(id=str(uuid4()), patient_id=patient_id, pack=PACK, tier=tier)
    db.add(assessment)
    db.flush()
    for r in reasons:
        db.add(
            CriterionResult(
                id=str(uuid4()),
                assessment_id=assessment.id,
                criterion_key=r.key,
                label=r.label,
                met=r.met,
                points=r.points,
                cited=list(r.cited),
            )
        )
    db.commit()
    return assessment
