"""US-022: synthetic data only (GET /personas, GET /clinician/patients, timelines)."""

from fastapi.testclient import TestClient

HEROES = {f"synth-hero-0{i}" for i in range(1, 7)}
CLINICIAN = "clinician-patel"


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _timeline(client: TestClient, headers: dict, patient: str) -> dict:
    response = client.get(f"/patients/{patient}/timeline", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _has_visit(body: dict) -> bool:
    return any(
        i["itemDate"] == "2023-03-14" and "riverside clinic" in str(i).lower()
        for i in body["items"]
    )


def test_tc227_start_screen_data_lists_only_synthetic_personas(client: TestClient) -> None:
    response = client.get("/personas")
    assert response.status_code == 200, response.text
    body = response.json()
    ids = [p["synthHeroId"] for p in body["patients"]]
    assert len(ids) == 6
    assert set(ids) == HEROES
    assert all(i.startswith("synth-hero-") for i in ids)
    assert len(body["roles"]) == 2


def test_tc230_clinician_sees_patient_records_marked_as_synthetic(client: TestClient) -> None:
    headers = _login(client, CLINICIAN)
    listing = client.get("/clinician/patients", headers=headers)
    assert listing.status_code == 200, listing.text
    assert {p["synthHeroId"] for p in listing.json()["patients"]} == HEROES
    for patient in ("synth-hero-01", "synth-hero-02"):
        body = _timeline(client, headers, patient)
        assert body["synthetic"] is True
        assert body["patientName"]


def test_tc231_patient_sees_own_record_marked_as_synthetic(client: TestClient) -> None:
    headers = _login(client, "synth-hero-01")
    body = _timeline(client, headers, "synth-hero-01")
    assert body["synthetic"] is True
    assert body["patientName"]
    assert _has_visit(body)


def test_tc233_the_api_works_with_all_outside_connections_blocked(client: TestClient) -> None:
    health = client.get("/health")
    assert health.status_code == 200, health.text
    personas = client.get("/personas")
    assert personas.status_code == 200, personas.text
    assert {p["synthHeroId"] for p in personas.json()["patients"]} == HEROES
    assert len(personas.json()["roles"]) == 2
    headers = _login(client, CLINICIAN)
    listing = client.get("/clinician/patients", headers=headers)
    assert listing.status_code == 200, listing.text
    assert {p["synthHeroId"] for p in listing.json()["patients"]} == HEROES
    assert _has_visit(_timeline(client, headers, "synth-hero-01"))
