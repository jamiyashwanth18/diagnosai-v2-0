"""Clinician routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.assessment.case_summary import build_case_summary
from app.assessment.service import clinician_patient_list
from app.auth import require_clinician
from app.database import get_db
from app.errors import CLINICIAN_ONLY, CLINICIANS_ONLY, NOT_SIGNED_IN, PATIENT_NOT_FOUND
from app.rules.codes import PENDING_LABEL, load_codes
from app.schemas import (
    CaseSummaryResponse,
    ClinicianPatientListResponse,
    CodeListRead,
    CodeListsResponse,
)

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
    "/clinician/condition-packs/axspa/code-lists",
    responses={
        NOT_SIGNED_IN.status: {"description": NOT_SIGNED_IN.message},
        CLINICIAN_ONLY.status: {"description": CLINICIAN_ONLY.message},
    },
)
def get_axspa_code_lists(
    _clinician: Annotated[object, Depends(require_clinician)],
) -> CodeListsResponse:
    """Read-only provisional ICD-10 and LOINC code lists, each labelled pending clinical review."""
    data = load_codes("axspa")
    return CodeListsResponse(
        pack="axspa",
        version=str(data.get("version", "")),
        review_status=PENDING_LABEL,
        code_lists=[
            CodeListRead(
                key=key,
                system=item["system"],
                review_status=item["review_status"],
                codes=item["codes"],
                text_terms=item["text_terms"],
            )
            for key, item in data["code_lists"].items()
        ],
    )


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
