from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tests.unit.test_persona_loader import _write


@pytest.fixture
def personas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write(tmp_path)
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))


def _token(client: TestClient, persona: str) -> dict:
    tok = client.post("/sessions", json={"persona": persona}).json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def test_ac040_no_session_is_401(client: TestClient, personas: None):
    assert client.get("/clinician/patients/x/case").status_code == 401


def test_ac040_patient_persona_is_403(client: TestClient, personas: None):
    h = _token(client, "synth-hero-01")
    assert client.get("/clinician/patients/synth-hero-01/case", headers=h).status_code == 403


def test_ac040_unknown_patient_is_404(client: TestClient, personas: None):
    h = _token(client, "clinician-chen")
    assert client.get("/clinician/patients/nobody/case", headers=h).status_code == 404
