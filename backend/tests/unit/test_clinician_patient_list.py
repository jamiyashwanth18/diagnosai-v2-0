from pathlib import Path

from sqlalchemy.orm import Session

from app.assessment.service import clinician_patient_list
from app.personas.loader import load_personas
from tests.unit.test_persona_loader import _write


def test_ac055_list_has_six_patients_each_with_reason_and_months(
    db_session: Session, tmp_path: Path, monkeypatch
):
    _write(tmp_path)
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))
    load_personas(db_session)
    db_session.commit()
    items = clinician_patient_list(db_session)
    assert len(items) == 6
    for item in items:
        assert item.reason
        assert item.months_of_history >= 0
        assert item.insufficient_history == (item.tier is None)
