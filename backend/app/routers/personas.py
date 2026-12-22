"""Persona picker routes."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.assessment.needs import what_we_need
from app.assessment.service import PACK, assess_risk_tier
from app.auth import require_clinician
from app.database import get_db
from app.models import Assessment, CriterionResult, DemoPersona, Patient
from app.personas.loader import CLINICIANS, HEROES, load_personas
from app.schemas import (
    ClinicianRole,
    CriterionResultRead,
    PatientRiskItem,
    PatientRiskListResponse,
    PersonaItem,
    PersonaListResponse,
)

router = APIRouter(tags=["Personas"])

ROLES = tuple(ClinicianRole(key=key, label=label) for key, label in CLINICIANS)


@router.get("/personas")
def list_personas(db: Annotated[Session, Depends(get_db)]) -> PersonaListResponse:
    """Six hero patients with availability, and the two clinician roles."""
    if db.scalar(select(func.count()).select_from(DemoPersona)) != len(HEROES):
        load_personas(db)
        db.commit()
    rows = db.scalars(select(DemoPersona).order_by(DemoPersona.persona_id)).all()
    return PersonaListResponse(
        patients=[
            PersonaItem(
                name=r.name,
                synth_hero_id=r.persona_id,
                available=r.available,
                unavailable_reason=r.unavailable_reason,
            )
            for r in rows
        ],
        roles=list(ROLES),
    )


@router.get("/patients/risk")
def list_patient_risk(
    db: Annotated[Session, Depends(get_db)],
    _clinician: Annotated[object, Depends(require_clinician)],
) -> PatientRiskListResponse:
    """Clinician screens only: each patient's risk tier next to the reasons behind it."""
    items = []
    if db.scalar(select(func.count()).select_from(DemoPersona)) != len(HEROES):
        load_personas(db)
        db.commit()
    rows = db.execute(
        select(DemoPersona, Patient)
        .join(Patient, Patient.persona_id == DemoPersona.persona_id)
        .order_by(DemoPersona.persona_id)
    ).all()
    for persona, patient in rows:
        assessment = db.scalars(
            select(Assessment).where(Assessment.patient_id == patient.id, Assessment.pack == PACK)
        ).first() or assess_risk_tier(db, patient.id)
        reasons = db.scalars(
            select(CriterionResult)
            .where(CriterionResult.assessment_id == assessment.id)
            .order_by(CriterionResult.id)
        ).all()
        items.append(
            PatientRiskItem(
                synth_hero_id=persona.persona_id,
                name=persona.name,
                tier=assessment.tier,
                what_we_need=what_we_need(assessment.tier),
                reasons=[
                    CriterionResultRead(
                        criterion_key=r.criterion_key,
                        label=r.label,
                        met=r.met,
                        points=r.points,
                        cited=r.cited,
                    )
                    for r in reasons
                ],
            )
        )
    return PatientRiskListResponse(patients=items)
