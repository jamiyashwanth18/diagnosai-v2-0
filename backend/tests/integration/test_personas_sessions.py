"""US-001: persona list and sessions (GET /personas, POST/GET/DELETE /sessions)."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

HEROES = [f"synth-hero-0{i}" for i in range(1, 7)]
CSV = "date,provider,diagnosis_code,type\n2024-01-05,Clinic A,M54.5,visit\n"


def _bundle(hero_id: str) -> dict:
    return {
        "resourceType": "Bundle",
        "type": "collection",
        "entry": [
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": hero_id,
                    "gender": "male",
                    "birthDate": "1990-02-03",
                }
            },
            {
                "resource": {
                    "resourceType": "Condition",
                    "id": f"{hero_id}-c1",
                    "subject": {"reference": f"Patient/{hero_id}"},
                    "code": {"text": "Back pain"},
                    "recordedDate": "2024-01-05",
                }
            },
        ],
    }


def _write_set(folder: Path, monkeypatch: pytest.MonkeyPatch, skip: tuple[str, ...] = ()) -> None:
    """The data set of the six hero personas, minus the files named in skip."""
    for hero_id in HEROES:
        bundle = f"{hero_id}-bundle.json"
        claims = f"{hero_id}-claims.csv"
        if bundle not in skip:
            (folder / bundle).write_text(json.dumps(_bundle(hero_id)))
        if claims not in skip:
            (folder / claims).write_text(CSV)
    monkeypatch.setenv("PERSONA_DATA_DIR", str(folder))


def _list(client: TestClient) -> dict:
    response = client.get("/personas")
    assert response.status_code == 200, response.text
    return response.json()


def test_tc042_persona_list_shows_six_hero_patients_and_two_clinicians(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_set(tmp_path, monkeypatch)
    body = _list(client)
    patients = body["patients"]
    assert len(patients) == 6
    by_id = {p["synthHeroId"]: p for p in patients}
    assert set(by_id) == set(HEROES)
    for patient in patients:
        assert patient["name"]
        assert isinstance(patient["available"], bool)
    assert by_id["synth-hero-01"]["name"] == "Maya Torres"
    assert by_id["synth-hero-01"]["available"] is True
    assert by_id["synth-hero-02"]["name"] == "Daniel Okafor"
    assert by_id["synth-hero-02"]["available"] is True

    roles = body["roles"]
    assert len(roles) == 2
    by_role = {r["key"]: r for r in roles}
    assert set(by_role) == {"clinician-patel", "clinician-chen"}
    assert "Dr. Patel" in by_role["clinician-patel"]["label"]
    assert "PCP" in by_role["clinician-patel"]["label"]
    assert "Dr. Chen" in by_role["clinician-chen"]["label"]
    assert "rheumatologist" in by_role["clinician-chen"]["label"]

    # A second call returns the same lists.
    assert _list(client) == body


def test_tc043_choosing_a_persona_needs_no_password(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_set(tmp_path, monkeypatch)
    created = client.post("/sessions", json={"persona": "synth-hero-01"})
    assert created.status_code in (200, 201), created.text
    body = created.json()
    assert body["token"]
    assert body["role"] == "patient"
    assert body["persona"] == "synth-hero-01"
    assert body["patient"] == "synth-hero-01"
    assert body["expiresAt"]

    tok = body["token"]
    current = client.get("/sessions/current", headers={"Authorization": f"Bearer {tok}"})
    assert current.status_code == 200, current.text
    now = current.json()
    assert now["persona"] == "synth-hero-01"
    assert now["role"] == "patient"
    assert now["patient"] == "synth-hero-01"


def test_tc044_starting_a_session_without_a_persona_is_rejected(client: TestClient) -> None:
    response = client.post("/sessions", json={})
    assert response.status_code == 422, response.text
    assert "token" not in response.json()


def test_tc045_starting_a_session_for_a_persona_that_does_not_exist_is_rejected(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_set(tmp_path, monkeypatch)
    response = client.post("/sessions", json={"persona": "synth-hero-99"})
    assert response.status_code == 400, response.text
    assert "token" not in response.json()

    body = _list(client)
    assert {p["synthHeroId"] for p in body["patients"]} == set(HEROES)
    assert len(body["roles"]) == 2


def test_tc058_switching_persona_without_a_session_is_refused(client: TestClient) -> None:
    response = client.delete("/sessions/current")
    assert response.status_code == 401, response.text


def test_tc012_an_unavailable_persona_cannot_be_selected(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_set(
        tmp_path,
        monkeypatch,
        skip=("synth-hero-06-bundle.json", "synth-hero-06-claims.csv"),
    )
    response = client.post("/sessions", json={"persona": "synth-hero-06"})
    assert response.status_code == 400, response.text
    assert "token" not in response.json()

    dana = {p["synthHeroId"]: p for p in _list(client)["patients"]}["synth-hero-06"]
    assert dana["available"] is False
