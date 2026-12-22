"""US-018: conflicting labels and summary notes of GET /clinician/patients/{patient_id}/case."""

from fastapi.testclient import TestClient

CHEN = "clinician-chen"
PRIYA = "synth-hero-02"


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _priya_case(client: TestClient) -> dict:
    headers = _login(client, CHEN)
    response = client.get(f"/clinician/patients/{PRIYA}/case", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _find(labels: list[dict], word: str) -> dict:
    found = [x for x in labels if word in x["label"].lower()]
    assert len(found) == 1, labels
    return found[0]


def test_tc124_priya_case_lists_fibromyalgia_and_anxiety_with_date_and_source(
    client: TestClient,
) -> None:
    case = _priya_case(client)
    labels = case["conflictingLabels"]
    assert len(labels) == 2, labels
    fibro = _find(labels, "fibromyalgia")
    anxiety = _find(labels, "anxiety")
    assert (fibro["date"] or "").startswith("2022-10-21")
    assert "clinic" in fibro["source"].lower()
    assert (anxiety["date"] or "").startswith("2023-02-04")
    assert "claim" in anxiety["source"].lower()


def test_tc126_case_summary_refused_without_a_session(client: TestClient) -> None:
    response = client.get(f"/clinician/patients/{PRIYA}/case")
    assert response.status_code == 401, response.text
    assert "conflictinglabels" not in response.text.lower()


def test_tc127_patient_persona_cannot_read_the_clinician_case(client: TestClient) -> None:
    headers = _login(client, PRIYA)
    response = client.get(f"/clinician/patients/{PRIYA}/case", headers=headers)
    assert response.status_code == 403, response.text
    assert "conflictinglabels" not in response.text.lower()


def test_tc128_case_summary_for_a_patient_that_does_not_exist(client: TestClient) -> None:
    headers = _login(client, CHEN)
    response = client.get("/clinician/patients/P-9999/case", headers=headers)
    assert response.status_code == 404, response.text
    assert "conflictinglabels" not in response.text.lower()


def test_tc129_fibromyalgia_explanation_covers_heel_pain_and_nsaid_response(
    client: TestClient,
) -> None:
    case = _priya_case(client)
    fibro = _find(case["conflictingLabels"], "fibromyalgia")
    text = fibro["explanation"].lower()
    assert "heel pain" in text
    assert "nsaid" in text
    assert "may not" in text


def test_tc131_summary_says_negative_hla_b27_and_normal_crp_do_not_rule_out_axspa(
    client: TestClient,
) -> None:
    case = _priya_case(client)
    notes = [n.lower() for n in case["summaryNotes"]]
    assert any(
        "hla-b27" in n and "crp" in n and "axspa" in n and "not rule out" in n for n in notes
    ), notes
