from sqlalchemy import select

from app.claims_loader import load_persona_claims
from app.fhir.loader import load_persona_bundle
from app.models import ClaimLine, TimelineItem

BUNDLE = {
    "resourceType": "Bundle",
    "type": "collection",
    "entry": [
        {"resource": {"resourceType": "Patient", "id": "p1", "gender": "male"}},
        {
            "resource": {
                "resourceType": "Condition",
                "id": "c1",
                "subject": {"reference": "Patient/p1"},
                "code": {"text": "Back pain"},
                "recordedDate": "2024-01-05",
            }
        },
    ],
}

CSV = (
    "date,provider,diagnosis_code,type\n"
    "2024-01-05,Clinic A,M54.5,visit\n"
    "2024-02-01,Pharm B,J45,pharmacy\n"
)


def test_ac011_stores_each_claim_line(db_session):
    load_persona_bundle(db_session, "pc1", BUNDLE, "a.json")
    load_persona_claims(db_session, "pc1", CSV, "pc1.csv")
    lines = db_session.scalars(select(ClaimLine).order_by(ClaimLine.row_number)).all()
    assert [(c.provider, c.diagnosis_code, c.claim_type) for c in lines] == [
        ("Clinic A", "M54.5", "visit"),
        ("Pharm B", "J45", "pharmacy"),
    ]
    assert str(lines[0].service_date) == "2024-01-05"


def test_ac012_same_visit_stays_separate_with_own_source(db_session):
    load_persona_bundle(db_session, "pc2", BUNDLE, "a.json")
    load_persona_claims(db_session, "pc2", CSV, "pc2.csv")
    items = db_session.scalars(select(TimelineItem)).all()
    same_day = [i for i in items if str(i.item_date) == "2024-01-05"]
    assert {i.source_tag for i in same_day} == {"record", "claim"}
    for item in same_day:
        assert (item.fhir_resource_id is None) != (item.claim_line_id is None)


def test_ac013_skips_row_without_date_and_loads_rest(db_session):
    load_persona_bundle(db_session, "pc3", BUNDLE, "a.json")
    text = CSV + ",Clinic C,I10,visit\n2024-03-01,Clinic D,E11,visit\n"
    run = load_persona_claims(db_session, "pc3", text, "pc3.csv")
    assert run.skipped_rows == [3]
    assert "Row 3" in run.messages[0]
    assert len(db_session.scalars(select(ClaimLine)).all()) == 3
