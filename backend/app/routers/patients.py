"""Patient routes."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.assessment.case_summary import _lookup_patient
from app.auth import check_patient_access, current_principal
from app.database import get_db
from app.errors import NOT_SIGNED_IN, NOT_YOUR_DATA, PATIENT_NOT_FOUND, TIMELINE_ITEM_NOT_FOUND
from app.models import PersonaSession
from app.schemas import TimelineResponse
from app.timeline.service import build_timeline

router = APIRouter(tags=["Patient"])


@router.get(
    "/patients/{patient_id}/timeline",
    responses={
        NOT_SIGNED_IN.status: {"description": NOT_SIGNED_IN.message},
        NOT_YOUR_DATA.status: {"description": NOT_YOUR_DATA.message},
        PATIENT_NOT_FOUND.status: {
            "description": f"{PATIENT_NOT_FOUND.message} / {TIMELINE_ITEM_NOT_FOUND.message}"
        },
    },
)
def get_timeline(
    patient_id: str,
    principal: Annotated[PersonaSession, Depends(current_principal)],
    db: Annotated[Session, Depends(get_db)],
    order: Annotated[Literal["asc", "desc"], Query()] = "desc",
    focus: Annotated[str | None, Query()] = None,
) -> TimelineResponse:
    """Records and claims merged in date order. Patient-safe: no tier, score or condition."""
    patient = _lookup_patient(db, patient_id)
    if patient is None:
        raise HTTPException(PATIENT_NOT_FOUND.status, PATIENT_NOT_FOUND.message)
    check_patient_access(principal, patient.persona_id)
    try:
        return build_timeline(db, patient, order, focus)
    except LookupError:
        raise HTTPException(
            TIMELINE_ITEM_NOT_FOUND.status, TIMELINE_ITEM_NOT_FOUND.message
        ) from None
