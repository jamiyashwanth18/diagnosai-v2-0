from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.models import PersonaSession
from tests.unit.test_persona_loader import _write


@pytest.fixture
def personas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write(tmp_path, skip="synth-hero-06")
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))


def _headers(client: TestClient, persona: str) -> dict[str, str]:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def test_ac067_patient_is_refused_the_clinician_list(client: TestClient, personas: None):
    response = client.get("/clinician/patients", headers=_headers(client, "synth-hero-01"))
    assert response.status_code == 403


def test_ac067_patient_is_refused_a_case_even_their_own(client: TestClient, personas: None):
    response = client.get(
        "/clinician/patients/synth-hero-01/case", headers=_headers(client, "synth-hero-01")
    )
    assert response.status_code == 403


def test_ac067_timeline_needs_a_token(client: TestClient, personas: None):
    assert client.get("/patients/synth-hero-01/timeline").status_code == 401


def test_ac066_persona_session_stores_no_password(client: TestClient):
    body = client.post("/sessions", json={"persona": "clinician-patel", "password": "x"})
    assert "password" not in body.text.lower()
    assert not any("password" in name.lower() for name in PersonaSession.__table__.columns.keys())
