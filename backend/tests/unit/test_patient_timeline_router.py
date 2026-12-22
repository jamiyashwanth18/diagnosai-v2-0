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


def test_ac016_no_session_is_401(client: TestClient, personas: None):
    assert client.get("/patients/synth-hero-01/timeline").status_code == 401


def test_ac016_patient_reads_own_timeline_in_order(client: TestClient, personas: None):
    h = _token(client, "synth-hero-01")
    r = client.get("/patients/synth-hero-01/timeline?order=asc", headers=h)
    assert r.status_code == 200
    body = r.json()
    assert body["order"] == "asc" and body["synthetic"] is True
    dates = [i["itemDate"] for i in body["items"]]
    assert dates and dates == sorted(dates)
    assert {i["sourceTag"] for i in body["items"]} == {"Record", "Insurance claim"}


def test_ac016_other_patient_is_403(client: TestClient, personas: None):
    h = _token(client, "synth-hero-01")
    assert client.get("/patients/synth-hero-02/timeline", headers=h).status_code == 403


def test_ac016_bad_order_is_422(client: TestClient, personas: None):
    h = _token(client, "synth-hero-01")
    assert (
        client.get("/patients/synth-hero-01/timeline?order=sideways", headers=h).status_code == 422
    )


def test_ac016_unknown_patient_is_404(client: TestClient, personas: None):
    h = _token(client, "clinician-chen")
    assert client.get("/patients/nobody/timeline", headers=h).status_code == 404
