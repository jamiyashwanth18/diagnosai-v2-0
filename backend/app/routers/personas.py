"""Persona picker routes."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DemoPersona
from app.personas.loader import HEROES, load_personas
from app.schemas import ClinicianRole, PersonaItem, PersonaListResponse

router = APIRouter(tags=["Personas"])

ROLES = (
    ClinicianRole(key="pcp", label="Primary care physician"),
    ClinicianRole(key="rheumatologist", label="Rheumatologist"),
)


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
