"""Clinician routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.assessment.case_summary import build_case_summary
from app.assessment.service import clinician_patient_list
from app.auth import require_clinician
from app.database import get_db
from app.errors import CLINICIAN_ONLY, CLINICIANS_ONLY, NOT_SIGNED_IN, PATIENT_NOT_FOUND
from app.schemas import CaseSummaryResponse, ClinicianPatientListResponse

router = APIRouter(tags=["Clinician"])


@router.get(
    "/clinician/patients",
    responses={
        NOT_SIGNED_IN.status: {"description": NOT_SIGNED_IN.message},
        CLINICIAN_ONLY.status: {"description": CLINICIAN_ONLY.message},
    },
)
def list_clinician_patients(
    db: Annotated[Session, Depends(get_db)],
    _clinician: Annotated[object, Depends(require_clinician)],
) -> ClinicianPatientListResponse:
    """The six hero patients with tier or insufficient history, reason and months of history."""
    return ClinicianPatientListResponse(patients=clinician_patient_list(db))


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
