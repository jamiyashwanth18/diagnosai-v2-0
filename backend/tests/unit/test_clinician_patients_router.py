from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tests.unit.test_persona_loader import _write


def _token(client: TestClient, persona: str) -> dict[str, str]:
    tok = client.post("/sessions", json={"persona": persona}).json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def test_ac055_without_a_session_is_refused(client: TestClient):
    assert client.get("/clinician/patients").status_code == 401


def test_ac055_patient_persona_is_refused(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _write(tmp_path)
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))
    resp = client.get("/clinician/patients", headers=_token(client, "synth-hero-01"))
    assert resp.status_code == 403


def test_ac055_clinician_gets_six_patients_with_status_reason_and_months(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _write(tmp_path)
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))
    resp = client.get("/clinician/patients", headers=_token(client, "clinician-chen"))
    assert resp.status_code == 200
    patients = resp.json()["patients"]
    assert [p["synthHeroId"] for p in patients] == [f"synth-hero-0{i}" for i in range(1, 7)]
    for p in patients:
        assert p["reason"]
        assert p["monthsOfHistory"] >= 0
        assert (p["tier"] is None) == p["insufficientHistory"]
        assert p["tier"] != "Insufficient history"
