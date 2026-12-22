"""Loads the six hero personas from their files and records which are available.

Each persona has <id>-bundle.json (FHIR bundle) and <id>-claims.csv in PERSONA_DATA_DIR.
A missing or invalid file marks only that persona unavailable, with a reason.
"""

import csv
import io
import json
import os
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.claims_loader import load_persona_claims
from app.fhir.loader import REJECTED, _record_run, load_persona_bundle
from app.fhir.validation import FhirValidationError, validate_bundle
from app.models import DemoPersona, Patient

HEROES = (
    ("synth-hero-01", "Maya Torres"),
    ("synth-hero-02", "Daniel Okafor"),
    ("synth-hero-03", "Hannah"),
    ("synth-hero-04", "Maya"),
    ("synth-hero-05", "Luis"),
    ("synth-hero-06", "Dana"),
)
CLINICIANS = (
    ("clinician-patel", "Dr. Patel, PCP"),
    ("clinician-chen", "Dr. Chen, rheumatologist"),
)
DEFAULT_DIR = Path(__file__).resolve().parent.parent / "data" / "personas"


def persona_dir() -> Path:
    return Path(os.getenv("PERSONA_DATA_DIR") or DEFAULT_DIR)


def _check_files(persona_id: str, directory: Path) -> tuple[str, str] | str:
    """Return (bundle text, claims text), or the reason the persona is unavailable."""
    texts: list[str] = []
    for suffix in ("bundle.json", "claims.csv"):
        path = directory / f"{persona_id}-{suffix}"
        if not path.is_file():
            return f"Persona file is missing: {path.name}"
        texts.append(path.read_text(encoding="utf-8", errors="replace"))
    return texts[0], texts[1]


def _load_one(session: Session, persona_id: str, directory: Path) -> str | None:
    """Load one persona. Returns None on success, else the reason it is unavailable."""
    files = _check_files(persona_id, directory)
    if isinstance(files, str):
        _record_run(session, persona_id, REJECTED, [files])
        return files
    bundle_text, claims_text = files
    bundle_name = f"{persona_id}-bundle.json"
    claims_name = f"{persona_id}-claims.csv"
    try:
        bundle = json.loads(bundle_text)
        validate_bundle(bundle)
    except (json.JSONDecodeError, FhirValidationError) as error:
        reason = f"Persona file is invalid: {bundle_name}: {error}"
        _record_run(session, persona_id, REJECTED, [reason])
        return reason
    if "date" not in (csv.DictReader(io.StringIO(claims_text)).fieldnames or []):
        reason = f"Persona file is invalid: {claims_name}: no date column."
        _record_run(session, persona_id, REJECTED, [reason])
        return reason
    load_persona_bundle(session, persona_id, bundle, bundle_name)
    load_persona_claims(session, persona_id, claims_text, claims_name)
    return None


def load_personas(session: Session, directory: Path | None = None) -> None:
    """Load every hero persona not loaded yet and record its availability. Caller commits."""
    directory = directory or persona_dir()
    for persona_id, name in HEROES:
        if session.scalar(select(Patient.id).where(Patient.persona_id == persona_id)):
            reason = None
        else:
            reason = _load_one(session, persona_id, directory)
        row = session.get(DemoPersona, persona_id)
        if row is None:
            row = DemoPersona(persona_id=persona_id, name=name)
            session.add(row)
        row.available = reason is None
        row.unavailable_reason = reason
        row.updated_at = datetime.now(UTC)
    session.flush()
