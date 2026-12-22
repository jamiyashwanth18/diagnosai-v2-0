"""Clinician routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.assessment.case_summary import build_case_summary
from app.auth import require_clinician
from app.database import get_db
from app.errors import CLINICIANS_ONLY, NOT_SIGNED_IN, PATIENT_NOT_FOUND
from app.schemas import CaseSummaryResponse

router = APIRouter(tags=["Clinician"])


@router.get(
    "/clinician/patients/{patient_id}/case",
    responses={
        NOT_SIGNED_IN.status: {"description": NOT_SIGNED_IN.message},
        CLINICIANS_ONLY.status: {"description": CLINICIANS_ONLY.message},
        PATIENT_NOT_FOUND.status: {"description": PATIENT_NOT_FOUND.message},
    },
)
def get_case(
    patient_id: str,
    _clinician: Annotated[object, Depends(require_clinician)],
    db: Annotated[Session, Depends(get_db)],
) -> CaseSummaryResponse:
    """One-page case summary from the latest assessment. Decision support only."""
    try:
        return build_case_summary(db, patient_id)
    except LookupError:
        raise HTTPException(PATIENT_NOT_FOUND.status, PATIENT_NOT_FOUND.message) from None
