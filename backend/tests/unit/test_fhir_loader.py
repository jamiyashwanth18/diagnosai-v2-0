import copy

import pytest
from sqlalchemy import func, select

from app.fhir.loader import load_persona_bundle
from app.fhir.validation import FhirValidationError
from app.models import FhirResource, LoadRun, Patient, TimelineItem

BUNDLE = {
    "resourceType": "Bundle",
    "type": "collection",
    "entry": [
        {
            "resource": {
                "resourceType": "Patient",
                "id": "p1",
                "gender": "male",
                "birthDate": "1990-02-03",
            }
        },
        {
            "resource": {
                "resourceType": "Condition",
                "id": "c1",
                "subject": {"reference": "Patient/p1"},
                "code": {"text": "Back pain"},
                "recordedDate": "2024-01-05",
            }
        },
        {"resource": {"resourceType": "Coverage", "id": "cv1"}},
    ],
}


def _count(session, model):
    return session.scalar(select(func.count()).select_from(model))


def test_ac008_stores_patient_resources_and_timeline(db_session):
    load_persona_bundle(db_session, "persona_a", BUNDLE, "a.json")
    assert _count(db_session, Patient) >= 1
    patient = db_session.scalar(select(Patient).where(Patient.persona_id == "persona_a"))
    items = db_session.scalars(
        select(TimelineItem).where(TimelineItem.patient_id == patient.id)
    ).all()
    assert [i.description for i in items] == ["Condition: Back pain"]


def test_ac009_keeps_unused_resource_without_evidence(db_session):
    load_persona_bundle(db_session, "persona_b", BUNDLE, "b.json")
    patient = db_session.scalar(select(Patient).where(Patient.persona_id == "persona_b"))
    row = db_session.scalar(
        select(FhirResource).where(
            FhirResource.patient_id == patient.id, FhirResource.resource_type == "Coverage"
        )
    )
    assert row is not None and row.evidence_eligible is False


def test_ac010_rejects_invalid_bundle_without_partial_patient(db_session):
    bad = copy.deepcopy(BUNDLE)
    del bad["entry"][1]["resource"]["subject"]
    with pytest.raises(FhirValidationError):
        load_persona_bundle(db_session, "persona_c", bad, "c.json")
    assert db_session.scalar(select(Patient).where(Patient.persona_id == "persona_c")) is None
    run = db_session.scalar(select(LoadRun).where(LoadRun.persona_id == "persona_c"))
    assert run.status == "rejected" and "subject" in run.messages[0]
