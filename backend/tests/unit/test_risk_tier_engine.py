from datetime import UTC, date, datetime

from sqlalchemy import select

from app.assessment.service import assess_risk_tier
from app.models import ClaimLine, CriterionResult, FhirBundle, FhirResource, LoadRun, Patient


def _patient(db, pid, born, conditions, providers=()):
    db.add(
        Patient(
            id=pid,
            persona_id=f"persona_{pid}",
            birth_date=born,
            is_synthetic=True,
            loaded_at=datetime.now(UTC),
        )
    )
    db.flush()
    db.add(
        LoadRun(
            id=f"lr{pid}",
            persona_id=f"persona_{pid}",
            status="ok",
            messages=[],
            ran_at=datetime.now(UTC),
            source_kind="claims",
            skipped_rows=[],
        )
    )
    db.add(FhirBundle(id=f"b{pid}", patient_id=pid, source_file="b.json", raw={}))
    db.flush()
    for i, text in enumerate(conditions):
        db.add(
            FhirResource(
                id=f"{pid}-r{i}",
                bundle_id=f"b{pid}",
                patient_id=pid,
                resource_type="Condition",
                fhir_id=f"f{i}",
                effective_date=date(2022, 1, 1),
                evidence_eligible=True,
                raw={"resourceType": "Condition", "code": {"text": text}},
            )
        )
    for i, prov in enumerate(providers):
        db.add(
            ClaimLine(
                id=f"{pid}-c{i}",
                patient_id=pid,
                load_run_id=f"lr{pid}",
                row_number=i,
                source_file="x.csv",
                service_date=date(2022, 1, 1),
                provider=prov,
            )
        )
    db.commit()


def test_ac029_marcus_strong_signals_is_high(db_session):
    _patient(
        db_session,
        "m",
        date(1998, 1, 1),
        ["Chronic back pain", "Inflammatory back pain", "HLA-B27 positive", "Uveitis"],
        ["A", "B", "C", "D"],
    )
    assert assess_risk_tier(db_session, "m").tier == "High"


def test_ac030_priya_is_moderate_or_high(db_session):
    _patient(
        db_session,
        "p",
        date(1990, 1, 1),
        [
            "Back pain",
            "HLA-B27 negative",
            "Fibromyalgia",
            "Anxiety",
            "Morning stiffness",
            "Good response to NSAIDs",
            "Family history of psoriasis",
        ],
    )
    assert assess_risk_tier(db_session, "p").tier in ("Moderate", "High")


def test_ac031_tier_is_stored_with_its_reasons(db_session):
    _patient(db_session, "l", date(1950, 1, 1), [])
    a = assess_risk_tier(db_session, "l")
    assert a.tier == "Low"
    rows = db_session.scalars(
        select(CriterionResult).where(CriterionResult.assessment_id == a.id)
    ).all()
    assert rows and not any(r.met for r in rows)
