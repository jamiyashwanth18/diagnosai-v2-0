"""US-021: clinician patient list (POST /sessions, GET /clinician/patients)."""

import pytest
from fastapi.testclient import TestClient

HEROES = [f"synth-hero-0{i}" for i in range(1, 7)]
CLINICIAN = "clinician-patel"


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    body = response.json()
    assert body["token"]
    return {"Authorization": f"Bearer {body['token']}"}


def _list(client: TestClient) -> dict:
    headers = _login(client, CLINICIAN)
    response = client.get("/clinician/patients", headers=headers)
    assert response.status_code == 200, response.text
    return {p["synthHeroId"]: p for p in response.json()["patients"]}


def _tier(entry: dict) -> str:
    return (entry["tier"] or "").lower()


def test_tc049_patient_persona_is_refused_the_clinician_patient_list(client: TestClient) -> None:
    created = client.post("/sessions", json={"persona": "synth-hero-01"})
    assert created.status_code in (200, 201), created.text
    assert created.json()["role"] == "patient"
    headers = {"Authorization": f"Bearer {created.json()['token']}"}
    response = client.get("/clinician/patients", headers=headers)
    assert response.status_code == 403, response.text
    assert "patients" not in response.json()


def test_tc053_clinician_persona_gets_the_six_hero_patients_with_status(client: TestClient) -> None:
    created = client.post("/sessions", json={"persona": CLINICIAN})
    assert created.status_code in (200, 201), created.text
    assert created.json()["role"] == "clinician"
    assert created.json()["patient"] is None
    headers = {"Authorization": f"Bearer {created.json()['token']}"}
    response = client.get("/clinician/patients", headers=headers)
    assert response.status_code == 200, response.text
    patients = response.json()["patients"]
    assert len(patients) == 6
    assert {p["synthHeroId"] for p in patients} == set(HEROES)
    for p in patients:
        assert p["tier"] or p["insufficientHistory"]
        assert p["reason"]
        assert isinstance(p["monthsOfHistory"], int)


def test_tc054_clinician_patient_list_without_a_session_is_refused(client: TestClient) -> None:
    response = client.get("/clinician/patients")
    assert response.status_code == 401, response.text


def test_tc068_marcus_gets_tier_high_in_the_list(client: TestClient) -> None:
    marcus = _list(client)["synth-hero-01"]
    assert _tier(marcus) == "high"
    assert marcus["insufficientHistory"] is False


def test_tc070_priya_gets_tier_moderate_or_high_in_the_list(client: TestClient) -> None:
    priya = _list(client)["synth-hero-02"]
    assert _tier(priya) in ("moderate", "high")


def test_tc072_tier_comes_with_its_reason_in_the_list(client: TestClient) -> None:
    entries = _list(client)
    for hero in ("synth-hero-01", "synth-hero-02"):
        assert entries[hero]["tier"]
        assert entries[hero]["reason"].strip()
    for entry in entries.values():
        if entry["tier"]:
            assert entry["reason"].strip()


def test_tc075_patient_cannot_read_the_clinician_patient_list(client: TestClient) -> None:
    headers = _login(client, "synth-hero-01")
    response = client.get("/clinician/patients", headers=headers)
    assert response.status_code == 403, response.text
    assert "tier" not in response.text


def test_tc077_tiers_are_refused_without_sign_in(client: TestClient) -> None:
    response = client.get("/clinician/patients")
    assert response.status_code == 401, response.text
    assert "tier" not in response.text


def test_tc061_luis_is_insufficient_history_never_low_in_the_list(client: TestClient) -> None:
    entries = _list(client)
    assert len(entries) == 6
    luis = entries["synth-hero-05"]
    assert luis["insufficientHistory"] is True
    assert _tier(luis) != "low"
    assert not luis["tier"]
    assert 9 <= luis["monthsOfHistory"] <= 11
    # A second read gives the same state.
    assert _list(client)["synth-hero-05"]["insufficientHistory"] is True


def test_tc063_luis_entry_shows_insufficient_history_and_a_patient_id(client: TestClient) -> None:
    luis = _list(client)["synth-hero-05"]
    assert luis["insufficientHistory"] is True
    assert luis["patientId"]


def test_tc066_the_list_tells_insufficient_history_apart_from_low(client: TestClient) -> None:
    entries = _list(client)
    luis = entries["synth-hero-05"]
    maya = entries["synth-hero-04"]
    assert luis["insufficientHistory"] is True
    assert not luis["tier"]
    assert maya["insufficientHistory"] is False
    assert _tier(maya) == "low"
    assert luis["insufficientHistory"] != maya["insufficientHistory"]


def test_tc134_list_holds_luis_with_insufficient_history_and_a_reason(client: TestClient) -> None:
    luis = _list(client)["synth-hero-05"]
    assert luis["insufficientHistory"] is True
    assert _tier(luis) != "low"
    assert luis["reason"].strip()
    assert luis["patientId"]


def test_tc141_luis_entry_holds_insufficient_history_with_a_reason(client: TestClient) -> None:
    luis = _list(client)["synth-hero-05"]
    assert luis["insufficientHistory"] is True
    assert luis["reason"].strip()


def test_tc167_list_includes_luis_with_a_patient_id(client: TestClient) -> None:
    luis = _list(client)["synth-hero-05"]
    assert luis["patientId"]
    assert luis["name"]


def test_tc107_clinician_list_shows_all_six_hero_patients_with_tier_reason_and_months(
    client: TestClient,
) -> None:
    entries = _list(client)
    assert set(entries) == set(HEROES)
    for entry in entries.values():
        assert bool(entry["tier"]) != entry["insufficientHistory"]
        assert entry["reason"].strip()
        assert isinstance(entry["monthsOfHistory"], int)
        assert entry["monthsOfHistory"] >= 0
    assert _tier(entries["synth-hero-01"]) == "high"
    assert _tier(entries["synth-hero-04"]) == "low"
    luis = entries["synth-hero-05"]
    assert luis["insufficientHistory"] is True
    assert not luis["tier"]
    assert 9 <= luis["monthsOfHistory"] <= 11
    others = [e for k, e in entries.items() if k != "synth-hero-05"]
    assert all(not e["insufficientHistory"] for e in others)


def test_tc108_patient_list_is_refused_when_not_signed_in(client: TestClient) -> None:
    response = client.get("/clinician/patients")
    assert response.status_code == 401, response.text
    assert "patients" not in response.json()


def test_tc109_patient_persona_cannot_read_the_clinician_list(client: TestClient) -> None:
    headers = _login(client, "synth-hero-01")
    response = client.get("/clinician/patients", headers=headers)
    assert response.status_code == 403, response.text
    body = response.json()
    assert "patients" not in body
    assert "monthsOfHistory" not in response.text


_ = pytest
