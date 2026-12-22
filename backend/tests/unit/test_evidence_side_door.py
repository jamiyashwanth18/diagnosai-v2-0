from datetime import UTC, date, datetime

from app.evidence.service import patient_top_evidence
from app.models import FhirBundle, FhirResource, Patient


def seed_patient(db, items):
    db.add(
        Patient(
            id="pm",
            persona_id="persona_m",
            birth_date=date(1964, 1, 15),
            is_synthetic=True,
            loaded_at=datetime.now(UTC),
        )
    )
    db.flush()
    db.add(FhirBundle(id="bm", patient_id="pm", source_file="x.json", raw={}))
    db.flush()
    for i, (rtype, text, when) in enumerate(items):
        db.add(
            FhirResource(
                id=f"r{i}",
                bundle_id="bm",
                patient_id="pm",
                resource_type=rtype,
                fhir_id=f"f{i}",
                effective_date=when,
                evidence_eligible=True,
                raw={"code": {"text": text}},
            )
        )
    db.commit()


def test_ac038_two_uveitis_episodes_are_cited_without_claims(db_session):
    seed_patient(
        db_session,
        [
            ("Condition", "Anterior uveitis", date(2018, 5, 1)),
            ("Condition", "Anterior uveitis", date(2021, 2, 1)),
        ],
    )
    items = patient_top_evidence(db_session, "pm")
    assert items[0]["key"] == "uveitis_episodes"
    assert "Uveitis" in items[0]["label"]


def test_ac038_one_uveitis_episode_is_not_enough(db_session):
    seed_patient(db_session, [("Condition", "Anterior uveitis", date(2018, 5, 1))])
    assert patient_top_evidence(db_session, "pm") == []
