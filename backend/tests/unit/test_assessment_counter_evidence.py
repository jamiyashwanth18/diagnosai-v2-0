from datetime import UTC, date, datetime

from app.engine.assessment import assess_with_counter_evidence
from app.models import Assessment, ClaimLine, FhirBundle, FhirResource, LoadRun, Patient


def _setup(db, texts, claims=0):
    db.add(
        Patient(
            id="h",
            persona_id="persona_h",
            birth_date=date(1990, 1, 1),
            is_synthetic=True,
            loaded_at=datetime.now(UTC),
        )
    )
    db.flush()
    db.add(
        LoadRun(
            id="lr",
            persona_id="persona_h",
            status="ok",
            messages=[],
            ran_at=datetime.now(UTC),
            source_kind="claims",
            skipped_rows=[],
        )
    )
    db.add(FhirBundle(id="b", patient_id="h", source_file="b.json", raw={}))
    db.flush()
    for i, t in enumerate(texts):
        db.add(
            FhirResource(
                id=f"r{i}",
                bundle_id="b",
                patient_id="h",
                resource_type="Condition",
                fhir_id=f"f{i}",
                effective_date=date(2022, 1, 1),
                evidence_eligible=True,
                raw={"resourceType": "Condition", "code": {"text": t}},
            )
        )
    for i in range(claims):
        db.add(
            ClaimLine(
                id=f"c{i}",
                patient_id="h",
                load_run_id="lr",
                row_number=i,
                source_file="x.csv",
                service_date=date(2022, 1, 1),
            )
        )
    db.commit()


def test_ac036_fibromyalgia_pattern_caps_tier_and_stores_counter_evidence(db_session):
    _setup(
        db_session,
        [
            "Widespread pain",
            "Poor sleep",
            "Labs normal",
            "Poor NSAID response",
            "Inflammatory back pain",
            "HLA-B27 positive",
            "Uveitis",
        ],
        claims=6,
    )
    a = assess_with_counter_evidence(db_session, "h")
    assert a.tier in ("low", "medium")
    assert a.alternative == "pattern consistent with fibromyalgia"
    assert all(i["source"] for i in a.counter_evidence)
    assert db_session.get(Assessment, a.id).counter_evidence


def test_ac035_no_pattern_leaves_alternative_empty(db_session):
    _setup(db_session, ["Back pain"])
    a = assess_with_counter_evidence(db_session, "h")
    assert a.alternative is None
