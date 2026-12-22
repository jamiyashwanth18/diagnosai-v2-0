"""US-015: access to GET /clinician/patients/{patient_id}/case and its error answers."""

import pytest
from fastapi.testclient import TestClient

CHEN = "clinician-chen"


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _refused(client: TestClient, patient_id: str, persona: str, status: int) -> None:
    headers = _login(client, persona)
    response = client.get(f"/clinician/patients/{patient_id}/case", headers=headers)
    assert response.status_code == status, response.text
    body = response.text.lower()
    assert "tierblock" not in body
    assert "topevidence" not in body


def _unsigned(client: TestClient, patient_id: str) -> None:
    response = client.get(f"/clinician/patients/{patient_id}/case")
    assert response.status_code == 401, response.text
    assert "tierblock" not in response.text.lower()


def test_tc035_patient_persona_cannot_read_extracted_findings(client: TestClient) -> None:
    _refused(client, "synth-hero-03", "synth-hero-03", 403)


def test_tc036_not_signed_in_cannot_read_extracted_findings(client: TestClient) -> None:
    _unsigned(client, "synth-hero-03")


def test_tc037_case_summary_for_an_unknown_patient(client: TestClient) -> None:
    _refused(client, "synth-hero-99", "clinician-patel", 404)


def test_tc040_rules_only_extraction_works_with_no_ai_service_configured(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "LLM_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    health = client.get("/health")
    assert health.status_code == 200, health.text
    assert health.json()["status"] == "ok"
    headers = _login(client, "clinician-patel")
    response = client.get("/clinician/patients/synth-hero-03/case", headers=headers)
    assert response.status_code == 200, response.text
    case = response.json()
    items = [
        i
        for i in case["topEvidence"] + case["evidenceFor"] + case["evidenceAgainst"]
        if i["timelineItemId"] == "tl-synth-hero-03-mri-2024-02-12"
    ]
    text = str(items).lower()
    assert "sclerosis" in text
    assert "edema" in text
    assert "erosion" in text


def test_tc099_case_summary_refused_without_sign_in(client: TestClient) -> None:
    _unsigned(client, "synth-rule-01")


def test_tc100_case_summary_for_a_patient_that_does_not_exist(client: TestClient) -> None:
    _refused(client, "synth-rule-99", CHEN, 404)


def test_tc104_patient_persona_cannot_read_the_spartan_points(client: TestClient) -> None:
    _refused(client, "synth-rule-01", "synth-hero-01", 403)


def test_tc076_patient_cannot_read_a_case_summary(client: TestClient) -> None:
    _refused(client, "synth-hero-01", "synth-hero-01", 403)


def test_tc065_case_of_an_unknown_patient_is_not_found(client: TestClient) -> None:
    _refused(client, "P-9999", CHEN, 404)


def test_tc086_patient_persona_cannot_read_hannahs_case(client: TestClient) -> None:
    _refused(client, "synth-hero-03", "synth-hero-03", 403)


def test_tc088_case_summary_refused_without_a_session(client: TestClient) -> None:
    _unsigned(client, "synth-hero-04")


def test_tc089_maya_as_a_patient_cannot_open_the_clinician_case(client: TestClient) -> None:
    _refused(client, "synth-hero-04", "synth-hero-04", 403)


def test_tc135_case_is_refused_when_no_one_is_signed_in(client: TestClient) -> None:
    _unsigned(client, "synth-hero-01")


def test_tc136_patient_persona_cannot_read_a_clinician_case(client: TestClient) -> None:
    _refused(client, "synth-hero-01", "synth-hero-01", 403)


def test_tc137_case_for_a_patient_that_does_not_exist(client: TestClient) -> None:
    _refused(client, "P-9999", CHEN, 404)


def test_tc113_summary_is_refused_when_not_signed_in(client: TestClient) -> None:
    _unsigned(client, "synth-hero-01")


def test_tc114_summary_of_a_patient_that_does_not_exist(client: TestClient) -> None:
    _refused(client, "P-9999", CHEN, 404)
