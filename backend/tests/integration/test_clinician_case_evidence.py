"""US-017: evidence for and against in GET /clinician/patients/{patient_id}/case."""

import json

from fastapi.testclient import TestClient

CLINICIAN = "clinician-patel"


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _text(value: object) -> str:
    return json.dumps(value).lower()


def _refused(client: TestClient, patient_id: str, persona: str, status: int) -> None:
    headers = _login(client, persona)
    response = client.get(f"/clinician/patients/{patient_id}/case", headers=headers)
    assert response.status_code == status, response.text
    body = response.text.lower()
    assert "evidencefor" not in body
    assert "evidenceagainst" not in body


def test_tc117_hannahs_case_lists_evidence_for_and_against(client: TestClient) -> None:
    headers = _login(client, CLINICIAN)
    response = client.get("/clinician/patients/synth-hero-03/case", headers=headers)
    assert response.status_code == 200, response.text
    case = response.json()
    pro = _text(case["evidenceFor"])
    assert "hla-b27" in pro
    assert "buttock" in pro
    assert "edema" in pro
    con = _text(case["evidenceAgainst"])
    assert "delivery" in con
    assert "sclerosis" in con and "iliac" in con
    assert "erosion" in con
    assert "c-reactive" in con or "crp" in con
    assert case["noEvidenceAgainstFound"] is False


def test_tc118_case_request_without_sign_in_is_refused(client: TestClient) -> None:
    response = client.get("/clinician/patients/synth-hero-03/case")
    assert response.status_code == 401, response.text
    body = response.text.lower()
    assert "evidencefor" not in body
    assert "evidenceagainst" not in body


def test_tc119_patient_persona_cannot_read_the_clinician_case(client: TestClient) -> None:
    _refused(client, "synth-hero-03", "synth-hero-03", 403)


def test_tc121_case_with_no_counter_evidence_says_none_was_found(client: TestClient) -> None:
    headers = _login(client, CLINICIAN)
    response = client.get("/clinician/patients/synth-evid-01/case", headers=headers)
    assert response.status_code == 200, response.text
    case = response.json()
    pro = _text(case["evidenceFor"])
    assert "hla-b27" in pro
    assert "inflammatory back pain" in pro
    assert "edema" in pro
    assert case["evidenceAgainst"] == []
    assert case["noEvidenceAgainstFound"] is True


def test_tc122_case_for_a_patient_that_does_not_exist(client: TestClient) -> None:
    _refused(client, "synth-evid-99", CLINICIAN, 404)
