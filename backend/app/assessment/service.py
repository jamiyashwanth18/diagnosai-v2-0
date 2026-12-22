"""Scores a patient and stores the tier with the reasons behind it."""

from uuid import uuid4

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.assessment.needs import INSUFFICIENT
from app.assessment.rules import MIN_HISTORY_DAYS, score
from app.models import Assessment, ClaimLine, CriterionResult, DemoPersona, Patient, TimelineItem
from app.personas.loader import HEROES, load_personas
from app.rules.service import build_facts
from app.schemas import ClinicianPatientItem

PACK = "risk_tier"


def clinician_patient_list(db: Session) -> list[ClinicianPatientItem]:
    """The hero patients with tier or insufficient history, a one-line reason and months of history."""
    if db.scalar(select(func.count()).select_from(DemoPersona)) != len(HEROES):
        load_personas(db)
        db.commit()
    rows = db.execute(
        select(DemoPersona, Patient)
        .join(Patient, Patient.persona_id == DemoPersona.persona_id)
        .order_by(DemoPersona.persona_id)
    ).all()
    items = []
    for persona, patient in rows:
        assessment = db.scalars(
            select(Assessment).where(Assessment.patient_id == patient.id, Assessment.pack == PACK)
        ).first() or assess_risk_tier(db, patient.id)
        first, last = db.execute(
            select(func.min(TimelineItem.item_date), func.max(TimelineItem.item_date)).where(
                TimelineItem.patient_id == patient.id
            )
        ).one()
        months = (last - first).days // 30 if first else 0
        insufficient = assessment.tier == INSUFFICIENT
        if insufficient:
            reason = (
                f"Only {months} months of records are reachable; "
                f"at least {MIN_HISTORY_DAYS // 30} are needed for a tier."
            )
        else:
            met = db.scalars(
                select(CriterionResult.label)
                .where(CriterionResult.assessment_id == assessment.id, CriterionResult.met)
                .order_by(CriterionResult.id)
            ).all()
            reason = "Signals: " + ", ".join(met[:3]) + "." if met else "No risk signals found."
        items.append(
            ClinicianPatientItem(
                patient_id=patient.id,
                synth_hero_id=persona.persona_id,
                name=persona.name,
                tier=None if insufficient else assessment.tier,
                insufficient_history=insufficient,
                reason=reason,
                months_of_history=months,
            )
        )
    return items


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
