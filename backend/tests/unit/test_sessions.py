import json
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import check_patient_access
from app.models import DemoPersona, PersonaSession
from tests.unit.test_persona_loader import _write


@pytest.fixture
def personas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write(tmp_path, skip="synth-hero-06")
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))


def _start(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code == 200, response.text
    return response.json()


def test_ac002_patient_session_is_scoped_to_its_patient(client: TestClient, personas: None):
    body = _start(client, "synth-hero-01")
    assert body["role"] == "patient" and body["patient"] == "synth-hero-01"
    tok = body["token"]
    current = client.get("/sessions/current", headers={"Authorization": f"Bearer {tok}"}).json()
    assert current["persona"] == "synth-hero-01" and current["patient"] == "synth-hero-01"


def test_ac003_clinician_session_has_no_patient(client: TestClient, personas: None):
    body = _start(client, "clinician-chen")
    assert body["role"] == "clinician" and body["patient"] is None


def test_ac001_session_needs_no_password_and_stores_only_a_hash(
    client: TestClient, db_session: Session, personas: None
):
    tok = _start(client, "synth-hero-02")["token"]
    row = db_session.scalars(select(PersonaSession)).one()
    assert row.token_hash != tok and tok not in json.dumps(row.__dict__, default=str)
    assert client.post("/sessions", json={}).status_code == 422


def test_ac001_unknown_persona_is_refused(client: TestClient, personas: None):
    response = client.post("/sessions", json={"persona": "synth-hero-99"})
    assert response.status_code == 400


def test_ac007_unavailable_persona_is_refused(
    client: TestClient, db_session: Session, personas: None
):
    response = client.post("/sessions", json={"persona": "synth-hero-06"})
    assert response.status_code == 400
    assert db_session.get(DemoPersona, "synth-hero-06").available is False
    assert db_session.scalars(select(PersonaSession)).first() is None


def test_ac004_switching_revokes_the_token(client: TestClient, personas: None):
    tok = _start(client, "synth-hero-01")["token"]
    headers = {"Authorization": f"Bearer {tok}"}
    assert client.delete("/sessions/current", headers=headers).status_code == 204
    assert client.get("/sessions/current", headers=headers).status_code == 401
    assert client.delete("/sessions/current").status_code == 401


def test_nfr004_patient_is_refused_other_patients_data():
    own = PersonaSession(role="patient", patient="synth-hero-01")
    check_patient_access(own, "synth-hero-01")
    with pytest.raises(HTTPException) as refused:
        check_patient_access(own, "synth-hero-02")
    assert refused.value.status_code == 403
    check_patient_access(PersonaSession(role="clinician", patient=None), "synth-hero-02")
