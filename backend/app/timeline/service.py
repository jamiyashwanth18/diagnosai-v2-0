"""Merged timeline of a patient's FHIR records and claim lines. Patient-safe: no tier, score or condition."""

from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ClaimLine, DemoPersona, Patient, TimelineItem
from app.schemas import TimelineItemRead, TimelineResponse


def build_timeline(
    db: Session, patient: Patient, order: Literal["asc", "desc"], focus: str | None
) -> TimelineResponse:
    rows = list(db.scalars(select(TimelineItem).where(TimelineItem.patient_id == patient.id)))
    claim_ids = [r.claim_line_id for r in rows if r.claim_line_id]
    claims = (
        {c.id: c for c in db.scalars(select(ClaimLine).where(ClaimLine.id.in_(claim_ids)))}
        if claim_ids
        else {}
    )
    rows.sort(key=lambda r: (r.item_date, r.id), reverse=order == "desc")
    items = []
    for r in rows:
        claim = claims.get(r.claim_line_id) if r.claim_line_id else None
        items.append(
            TimelineItemRead(
                id=r.id,
                item_date=r.item_date,
                description=r.description,
                provider=r.provider,
                source_tag=r.source_tag,
                diagnosis_code=claim.diagnosis_code if claim else None,
                claim_type=claim.claim_type if claim else None,
                focused=focus is not None and r.id == focus,
            )
        )
    persona = db.get(DemoPersona, patient.persona_id)
    return TimelineResponse(
        patient_id=patient.persona_id,
        patient_name=persona.name if persona else patient.persona_id,
        synthetic=patient.is_synthetic,
        order=order,
        focus=focus,
        items=items,
    )
