from datetime import UTC, date, datetime

import pytest

from app.assessment.case_summary import DISCLAIMER, build_case_summary
from app.models import FhirBundle, FhirResource, Patient


def _seed(db, texts):
    db.add(
        Patient(
            id="cs1",
            persona_id="persona_cs",
            birth_date=date(1990, 1, 1),
            is_synthetic=True,
            loaded_at=datetime.now(UTC),
        )
    )
    db.flush()
    db.add(FhirBundle(id="csb", patient_id="cs1", source_file="b.json", raw={}))
    db.flush()
    for i, t in enumerate(texts):
        db.add(
            FhirResource(
                id=f"csr{i}",
                bundle_id="csb",
                patient_id="cs1",
                resource_type="Condition",
                fhir_id=f"f{i}",
                effective_date=date(2022, 1 + i, 1),
                evidence_eligible=True,
                raw={"resourceType": "Condition", "code": {"text": t}},
            )
        )
    db.commit()


def test_ac040_case_holds_every_section(db_session):
    _seed(db_session, ["Back pain", "HLA-B27 positive", "Uveitis", "Uveitis", "Sacroiliitis", "x"])
    case = build_case_summary(db_session, "cs1")
    assert case.tier_block.tier in ("High", "Moderate", "Low", "Insufficient history")
    assert len(case.top_evidence) <= 5
    assert case.criteria and case.suggested_workup
    assert case.disclaimer == DISCLAIMER


def test_ac041_tier_and_reason_share_the_first_block(db_session):
    _seed(db_session, ["Back pain", "HLA-B27 positive"])
    case = build_case_summary(db_session, "cs1")
    assert case.tier_block.tier and case.tier_block.reason
    assert next(iter(case.model_dump())) == "tier_block"


def test_ac040_unknown_patient_raises(db_session):
    with pytest.raises(LookupError):
        build_case_summary(db_session, "nobody")
