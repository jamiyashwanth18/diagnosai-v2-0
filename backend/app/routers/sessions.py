"""Persona session routes: no password, opaque server-side tokens."""

import secrets
from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors
from app.auth import (
    CLINICIAN_ROLE,
    PATIENT_ROLE,
    SESSION_LIFETIME,
    current_principal,
    hash_token,
)
from app.database import get_db
from app.models import DemoPersona, PersonaSession
from app.personas.loader import CLINICIANS, load_personas
from app.schemas import CurrentPrincipal, SessionCreate, SessionResponse

router = APIRouter(tags=["Sessions"])


def _fail(error: errors.ErrorCode) -> HTTPException:
    return HTTPException(error.status, error.message)


@router.post(
    "/sessions",
    responses={
        errors.PERSONA_NOT_FOUND.status: {"description": errors.PERSONA_NOT_FOUND.message},
    },
)
def create_session(body: SessionCreate, db: Annotated[Session, Depends(get_db)]) -> SessionResponse:
    """Start a session from a persona. 400: unknown or unavailable persona."""
    persona = body.persona.strip()
    patient: str | None = None
    if persona in dict(CLINICIANS):
        role = CLINICIAN_ROLE
    else:
        row = db.get(DemoPersona, persona)
        if row is None:
            load_personas(db)
            db.commit()
            row = db.get(DemoPersona, persona)
        if row is None:
            raise _fail(errors.PERSONA_NOT_FOUND)
        if not row.available:
            raise _fail(errors.PERSONA_UNAVAILABLE)
        role, patient = PATIENT_ROLE, persona
    now = datetime.now(UTC)
    token = secrets.token_urlsafe(32)
    row_session = PersonaSession(
        id=str(uuid4()),
        token_hash=hash_token(token),
        role=role,
        persona_id=persona,
        patient=patient,
        created_at=now,
        expires_at=now + SESSION_LIFETIME,
    )
    db.add(row_session)
    db.commit()
    return SessionResponse(
        token=token, role=role, persona=persona, patient=patient, expires_at=row_session.expires_at
    )


@router.get(
    "/sessions/current",
    responses={errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message}},
)
def current_session(
    principal: Annotated[PersonaSession, Depends(current_principal)],
) -> CurrentPrincipal:
    """The current principal."""
    return CurrentPrincipal(
        role=principal.role,
        persona=principal.persona_id,
        patient=principal.patient,
        expires_at=principal.expires_at,
    )


@router.delete(
    "/sessions/current",
    status_code=204,
    responses={errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message}},
)
def end_session(
    principal: Annotated[PersonaSession, Depends(current_principal)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    """Switch persona: revoke the token."""
    row = db.scalars(select(PersonaSession).where(PersonaSession.id == principal.id)).one()
    row.revoked_at = datetime.now(UTC)
    db.commit()
    return Response(status_code=204)
