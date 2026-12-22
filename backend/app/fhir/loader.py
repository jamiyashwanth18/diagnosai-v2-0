"""Loads a persona's synthetic FHIR R4 bundle into the patient's case, in one transaction."""

import uuid
from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.extraction.service import process_report
from app.fhir.validation import FhirValidationError, validate_bundle
from app.models import FhirBundle, FhirResource, LoadRun, Patient, TimelineItem

LOADED = "loaded"
REJECTED = "rejected"
RECORD_TAG = "record"

# Resource types the product uses as evidence, and where each keeps its date.
DATE_PATHS: dict[str, tuple[tuple[str, ...], ...]] = {
    "Encounter": (("period", "start"),),
    "Condition": (("onsetDateTime",), ("recordedDate",)),
    "Observation": (("effectiveDateTime",), ("issued",)),
    "MedicationRequest": (("authoredOn",),),
    "Procedure": (("performedDateTime",), ("performedPeriod", "start")),
    "DiagnosticReport": (("effectiveDateTime",), ("issued",)),
}


def _parse_date(value: Any) -> date | None:
    if not isinstance(value, str) or len(value) < 10:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def _effective_date(resource: dict[str, Any]) -> date | None:
    for path in DATE_PATHS.get(resource["resourceType"], ()):
        value: Any = resource
        for key in path:
            value = value.get(key) if isinstance(value, dict) else None
        parsed = _parse_date(value)
        if parsed:
            return parsed
    return None


def _concept_text(concept: Any) -> str | None:
    if not isinstance(concept, dict):
        return None
    if concept.get("text"):
        return str(concept["text"])
    for coding in concept.get("coding") or []:
        if isinstance(coding, dict) and (coding.get("display") or coding.get("code")):
            return str(coding.get("display") or coding.get("code"))
    return None


def _description(resource: dict[str, Any]) -> str:
    rtype = resource["resourceType"]
    concept = (
        resource.get("code")
        or resource.get("medicationCodeableConcept")
        or resource.get("class")
        or (resource.get("type") or [None])[0]
    )
    if isinstance(concept, dict) and "code" in concept and "system" in concept:
        concept = {"coding": [concept]}  # Encounter.class is a Coding
    text = _concept_text(concept) or _concept_text((resource.get("reasonCode") or [None])[0])
    return f"{rtype}: {text}"[:500] if text else rtype


def _provider(resource: dict[str, Any]) -> str | None:
    for field in ("requester", "performer", "recorder", "asserter", "serviceProvider"):
        value = resource.get(field)
        if isinstance(value, list):
            value = value[0] if value else None
        if isinstance(value, dict) and value.get("display"):
            return str(value["display"])[:255]
    return None


def _store(
    session: Session,
    persona_id: str,
    bundle: dict[str, Any],
    source_file: str,
    resources: list[dict[str, Any]],
) -> Patient:
    patient_json = next(r for r in resources if r["resourceType"] == "Patient")
    patient = Patient(
        id=str(uuid.uuid4()),
        persona_id=persona_id,
        birth_date=_parse_date(patient_json.get("birthDate")),
        sex=patient_json.get("gender"),
        is_synthetic=True,
        loaded_at=datetime.now(UTC),
    )
    session.add(patient)
    session.flush()
    row = FhirBundle(
        id=str(uuid.uuid4()), patient_id=patient.id, source_file=source_file[:255], raw=bundle
    )
    session.add(row)
    session.flush()
    for resource in resources:
        rtype = resource["resourceType"]
        eligible = rtype in DATE_PATHS
        stored = FhirResource(
            id=str(uuid.uuid4()),
            bundle_id=row.id,
            patient_id=patient.id,
            resource_type=rtype[:64],
            fhir_id=resource["id"][:128],
            effective_date=_effective_date(resource),
            evidence_eligible=eligible,
            raw=resource,
        )
        session.add(stored)
        session.flush()
        if rtype == "DiagnosticReport":
            process_report(session, stored.id)
        if eligible and stored.effective_date:
            fhir_id = stored.fhir_id
            # A report id "rpt-<rest>" gets the readable timeline id "tl-<rest>".
            timeline_id = f"tl-{fhir_id[4:]}" if fhir_id.startswith("rpt-") else str(uuid.uuid4())
            session.add(
                TimelineItem(
                    id=timeline_id[:36],
                    patient_id=patient.id,
                    source_tag=RECORD_TAG,
                    fhir_resource_id=stored.id,
                    item_date=stored.effective_date,
                    description=_description(resource),
                    provider=_provider(resource),
                )
            )
    session.flush()
    return patient


def _record_run(session: Session, persona_id: str, status: str, messages: list[str]) -> None:
    session.add(
        LoadRun(
            id=str(uuid.uuid4()),
            persona_id=persona_id[:32],
            status=status,
            messages=messages,
            ran_at=datetime.now(UTC),
        )
    )
    session.flush()


def load_persona_bundle(
    session: Session, persona_id: str, bundle: Any, source_file: str
) -> Patient:
    """Validate and store the bundle, all or nothing.

    A bundle that is not valid FHIR R4 raises FhirValidationError, creates no patient and
    leaves a rejected load_run. The caller commits.
    """
    try:
        resources = validate_bundle(bundle)
        if session.scalar(select(Patient).where(Patient.persona_id == persona_id)):
            raise FhirValidationError([f"Persona {persona_id!r} already has a loaded patient."])
        with session.begin_nested():
            patient = _store(session, persona_id, bundle, source_file, resources)
    except FhirValidationError as error:
        _record_run(session, persona_id, REJECTED, error.problems)
        raise
    except Exception as error:
        _record_run(session, persona_id, REJECTED, [f"Load failed: {error}"])
        raise
    _record_run(session, persona_id, LOADED, [])
    return patient
