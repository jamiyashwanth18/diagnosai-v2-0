import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DemoPersona, LoadRun, Patient
from app.personas.loader import HEROES, load_personas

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
                "onsetDateTime": "2020-01-02",
            }
        },
    ],
}
CLAIMS = "date,provider,diagnosis_code,type\n2021-03-04,Clinic,M54.5,visit\n"


def _write(directory: Path, skip: str = "", bad_bundle: str = "") -> None:
    for pid, _ in HEROES:
        if pid == skip:
            continue
        text = '{"resourceType": "Bun' if pid == bad_bundle else json.dumps(BUNDLE)
        (directory / f"{pid}-bundle.json").write_text(text)
        (directory / f"{pid}-claims.csv").write_text(CLAIMS)


def _rows(db: Session) -> dict[str, DemoPersona]:
    return {r.persona_id: r for r in db.scalars(select(DemoPersona))}


def test_ac006_loads_bundle_and_claims_of_each_persona(db_session: Session, tmp_path: Path):
    _write(tmp_path)
    load_personas(db_session, tmp_path)
    rows = _rows(db_session)
    assert len(rows) == 6 and all(r.available for r in rows.values())
    assert len(db_session.scalars(select(Patient)).all()) >= 6
    kinds = {r.source_kind for r in db_session.scalars(select(LoadRun))}
    assert {"fhir", "claims"} <= kinds


def test_ac007_missing_files_mark_only_that_persona_unavailable(
    db_session: Session, tmp_path: Path
):
    _write(tmp_path, skip="synth-hero-06")
    load_personas(db_session, tmp_path)
    rows = _rows(db_session)
    assert not rows["synth-hero-06"].available
    assert "missing" in rows["synth-hero-06"].unavailable_reason
    assert all(r.available for k, r in rows.items() if k != "synth-hero-06")


def test_ac007_invalid_bundle_marks_only_that_persona_unavailable(
    db_session: Session, tmp_path: Path
):
    _write(tmp_path, bad_bundle="synth-hero-05")
    load_personas(db_session, tmp_path)
    rows = _rows(db_session)
    assert not rows["synth-hero-05"].available
    assert "invalid" in rows["synth-hero-05"].unavailable_reason
    assert db_session.scalar(select(Patient).where(Patient.persona_id == "synth-hero-05")) is None
    assert all(r.available for k, r in rows.items() if k != "synth-hero-05")
