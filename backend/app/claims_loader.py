"""Loads a persona's synthetic claims CSV (date, provider, diagnosis_code, type).

Each line is stored as its own claim_line with a timeline item tagged "claim"; it is never
merged with a FHIR record of the same visit. A row without a valid date is skipped and its
row number (data rows, 1-based) is recorded on the load run.
"""

import csv
import io
import uuid
from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ClaimLine, LoadRun, Patient, TimelineItem

CLAIM_TAG = "claim"
CLAIMS_KIND = "claims"


def _clean(value: str | None, limit: int) -> str | None:
    value = (value or "").strip()
    return value[:limit] or None


def load_persona_claims(session: Session, persona_id: str, text: str, source_file: str) -> LoadRun:
    """Store the claim lines of a persona. The caller commits."""
    patient = session.scalar(select(Patient).where(Patient.persona_id == persona_id))
    if patient is None:
        raise ValueError(f"Persona {persona_id!r} has no loaded patient.")
    run = LoadRun(
        id=str(uuid.uuid4()),
        persona_id=persona_id[:32],
        status="loaded",
        messages=[],
        source_kind=CLAIMS_KIND,
        skipped_rows=[],
        ran_at=datetime.now(UTC),
    )
    session.add(run)
    session.flush()
    skipped: list[int] = []
    messages: list[str] = []
    for number, row in enumerate(csv.DictReader(io.StringIO(text)), start=1):
        try:
            service_date = date.fromisoformat((row.get("date") or "").strip())
        except ValueError:
            skipped.append(number)
            messages.append(f"Row {number} skipped: missing or invalid date.")
            continue
        provider = _clean(row.get("provider"), 255)
        code = _clean(row.get("diagnosis_code"), 32)
        claim_type = _clean(row.get("type"), 32)
        line = ClaimLine(
            id=str(uuid.uuid4()),
            patient_id=patient.id,
            load_run_id=run.id,
            row_number=number,
            source_file=source_file[:255],
            service_date=service_date,
            provider=provider,
            diagnosis_code=code,
            claim_type=claim_type,
        )
        session.add(line)
        session.flush()
        label = " ".join(p for p in (claim_type, code) if p) or "claim"
        session.add(
            TimelineItem(
                id=str(uuid.uuid4()),
                patient_id=patient.id,
                source_tag=CLAIM_TAG,
                claim_line_id=line.id,
                item_date=service_date,
                description=f"Claim: {label}"[:500],
                provider=provider,
            )
        )
    run.skipped_rows = skipped
    run.messages = messages
    session.flush()
    return run
