from datetime import date

from app.evidence.service import patient_top_evidence
from tests.unit.test_evidence_side_door import seed_patient


def test_ac039_patient_reported_stiffness_has_its_own_source_label(db_session):
    seed_patient(
        db_session,
        [
            ("Observation", "Patient-reported morning back stiffness", date(2022, 1, 1)),
            ("Condition", "Chronic low back pain", date(2014, 3, 1)),
        ],
    )
    items = patient_top_evidence(db_session, "pm")
    assert len(items) == 1
    assert items[0]["key"] == "patient_reported_stiffness"
    assert items[0]["sourceLabel"] == "Patient-reported"
