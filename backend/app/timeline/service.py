"""Merged timeline of a patient's FHIR records and claim lines. Patient-safe: no tier, score or condition."""

from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.evidence.sources import PATIENT_REPORTED, PATIENT_REPORTED_MARK
from app.models import ClaimLine, DemoPersona, Patient, TimelineItem
from app.schemas import TimelineItemRead, TimelineResponse


def timeline_source_tag(row: TimelineItem) -> str:
    """One tag: a claim line is an 'Insurance claim', a patient-reported note keeps its own
    label, every other item is a 'Record'. Case evidence shows this same tag."""
    if row.claim_line_id:
        return "Insurance claim"
    if PATIENT_REPORTED_MARK in row.description.lower():
        return PATIENT_REPORTED
    return "Record"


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
    if focus is not None and focus not in {r.id for r in rows}:
        raise LookupError(focus)
    # Same-day ties: records before claims, in either direction (stable sort).
    rows.sort(key=lambda r: (r.claim_line_id is not None, r.id))
    rows.sort(key=lambda r: r.item_date, reverse=order == "desc")
    items = []
    for r in rows:
        claim = claims.get(r.claim_line_id) if r.claim_line_id else None
        items.append(
            TimelineItemRead(
                id=r.id,
                item_date=r.item_date,
                description=r.description,
                provider=r.provider,
                source_tag=timeline_source_tag(r),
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
