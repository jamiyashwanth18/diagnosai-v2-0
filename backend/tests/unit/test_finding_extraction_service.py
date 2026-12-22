import base64

from sqlalchemy import select

from app.extraction.service import process_report
from app.fhir.loader import load_persona_bundle
from app.models import ExtractedFinding, FhirResource

TEXT = "Sclerosis and edema on the iliac side only with no erosions."

BUNDLE = {
    "resourceType": "Bundle",
    "type": "collection",
    "entry": [
        {"resource": {"resourceType": "Patient", "id": "p1", "gender": "female"}},
        {
            "resource": {
                "resourceType": "DiagnosticReport",
                "id": "r1",
                "status": "final",
                "code": {"text": "MRI sacroiliac joints"},
                "subject": {"reference": "Patient/p1"},
                "presentedForm": [{"data": base64.b64encode(TEXT.encode()).decode()}],
            }
        },
    ],
}


def _report(db_session):
    load_persona_bundle(db_session, "persona_x", BUNDLE, "x.json")
    return db_session.scalar(
        select(FhirResource).where(FhirResource.resource_type == "DiagnosticReport")
    )


def test_ac014_stores_findings_linked_to_the_report(db_session):
    report = _report(db_session)
    process_report(db_session, report.id)
    rows = db_session.scalars(
        select(ExtractedFinding).where(ExtractedFinding.fhir_resource_id == report.id)
    ).all()
    got = {(r.code, r.negated, r.laterality) for r in rows}
    assert got == {
        ("sclerosis", False, "iliac_only"),
        ("edema", False, "iliac_only"),
        ("erosions", True, None),
    }


def test_ac015_works_without_outside_service_and_is_repeatable(db_session):
    report = _report(db_session)
    process_report(db_session, report.id)
    process_report(db_session, report.id)
    rows = db_session.scalars(
        select(ExtractedFinding).where(ExtractedFinding.fhir_resource_id == report.id)
    ).all()
    assert len(rows) == 3 and {r.method for r in rows} == {"rules"}
