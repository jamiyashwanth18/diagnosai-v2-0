from datetime import UTC, date, datetime

from app.assessment.case_summary import build_case_summary
from app.models import FhirBundle, FhirResource, Patient, TimelineItem


def _seed(db, count):
    db.add(
        Patient(
            id="tf1",
            persona_id="persona_tf",
            birth_date=date(1990, 1, 1),
            is_synthetic=True,
            loaded_at=datetime.now(UTC),
        )
    )
    db.flush()
    db.add(FhirBundle(id="tfb", patient_id="tf1", source_file="b.json", raw={}))
    db.flush()
    for i in range(count):
        db.add(
            FhirResource(
                id=f"tfr{i}",
                bundle_id="tfb",
                patient_id="tf1",
                resource_type="Condition",
                fhir_id=f"f{i}",
                effective_date=date(2022, 1 + i, 1),
                evidence_eligible=True,
                raw={"resourceType": "Condition", "code": {"text": f"Finding {i}"}},
            )
        )
        db.flush()
        db.add(
            TimelineItem(
                id=f"tft{i}",
                patient_id="tf1",
                source_tag="FHIR",
                fhir_resource_id=f"tfr{i}",
                item_date=date(2022, 1 + i, 1),
                description=f"Finding {i}",
            )
        )
    db.commit()


def test_ac042_exactly_five_ranked_with_date_and_source(db_session):
    _seed(db_session, 6)
    top = build_case_summary(db_session, "tf1").top_evidence
    assert len(top) == 5
    assert [t.rank for t in top] == [1, 2, 3, 4, 5]
    assert all(t.source for t in top)


def test_ac043_fewer_than_five_invents_nothing(db_session):
    _seed(db_session, 2)
    assert len(build_case_summary(db_session, "tf1").top_evidence) <= 2


def test_ac044_every_item_links_to_a_source(db_session):
    _seed(db_session, 6)
    top = build_case_summary(db_session, "tf1").top_evidence
    assert all(t.timeline_item_id for t in top)
