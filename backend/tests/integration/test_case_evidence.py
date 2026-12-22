"""US-016: top evidence of GET /clinician/patients/{patient_id}/case."""

from fastapi.testclient import TestClient

CLINICIAN = "clinician-chen"
MARCUS = "synth-hero-01"


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def test_tc162_patient_with_six_evidence_items_shows_exactly_five_ranked(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    response = client.get(f"/clinician/patients/{MARCUS}/case", headers=headers)
    assert response.status_code == 200, response.text
    top = response.json()["topEvidence"]
    assert len(top) == 5
    assert [item["rank"] for item in top] == [1, 2, 3, 4, 5]
    for item in top:
        assert item["date"]
        assert item["source"]
    text = str(top).lower()
    assert "2023-02-20" not in text


def test_tc164_case_request_without_sign_in_is_refused(client: TestClient) -> None:
    response = client.get(f"/clinician/patients/{MARCUS}/case")
    assert response.status_code == 401, response.text
    assert "topevidence" not in response.text.lower()


def test_tc165_patient_persona_cannot_read_a_clinician_case(client: TestClient) -> None:
    headers = _login(client, MARCUS)
    response = client.get(f"/clinician/patients/{MARCUS}/case", headers=headers)
    assert response.status_code == 403, response.text
    assert "topevidence" not in response.text.lower()


def test_tc166_case_of_a_patient_that_does_not_exist(client: TestClient) -> None:
    headers = _login(client, CLINICIAN)
    response = client.get("/clinician/patients/P-9999/case", headers=headers)
    assert response.status_code == 404, response.text
    assert "topevidence" not in response.text.lower()
