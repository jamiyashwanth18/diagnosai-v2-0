"""US-020: suggested workup in GET /clinician/patients/{patient_id}/case."""

import json

from fastapi.testclient import TestClient

CLINICIAN = "clinician-chen"
HANNAH_CLINICIAN = "clinician-patel"
ACTION_WORDS = ("order", "schedule", "book", "bill", "prescribe", "refer to billing")
BIOLOGICS = (
    "biologic",
    "tnf",
    "adalimumab",
    "etanercept",
    "infliximab",
    "secukinumab",
    "ixekizumab",
    "certolizumab",
    "golimumab",
)


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _case(client: TestClient, patient_id: str, persona: str = CLINICIAN) -> dict:
    headers = _login(client, persona)
    response = client.get(f"/clinician/patients/{patient_id}/case", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _workup(case: dict) -> list[dict]:
    items = case["suggestedWorkup"]
    assert isinstance(items, list)
    assert len(items) >= 1
    return items


def _assert_suggestion_only(case: dict) -> None:
    for item in _workup(case):
        assert set(item.keys()) <= {"text", "reason", "evidence"}, item.keys()
        first = item["text"].strip().lower().split()[0]
        assert first not in ACTION_WORDS, item["text"]
    texts = [json.dumps(i).lower() for i in _workup(case)] + [
        str(case.get("disclaimer") or "").lower()
    ]
    for text in texts:
        assert "has axspa" not in text
        assert "diagnosed with axspa" not in text
        assert "is diagnosed" not in text
        assert "has been scheduled" not in text
        assert "order placed" not in text
        assert "appointment booked" not in text


def test_tc153_marcus_workup_items_each_give_a_reason_tied_to_his_evidence(
    client: TestClient,
) -> None:
    case = _case(client, "synth-hero-01")
    items = _workup(case)
    anchors = ("inflammatory", "back pain", "hla-b27", "uveitis", "provider", "young", "onset")
    for item in items:
        reason = (item["reason"] or "").strip()
        assert reason, item
        assert any(a in reason.lower() for a in anchors), reason


def test_tc155_workup_is_refused_without_a_session(client: TestClient) -> None:
    response = client.get("/clinician/patients/synth-hero-01/case")
    assert response.status_code == 401, response.text
    assert "suggestedworkup" not in response.text.lower()


def test_tc156_a_patient_persona_cannot_read_the_workup(client: TestClient) -> None:
    headers = _login(client, "synth-hero-01")
    response = client.get("/clinician/patients/synth-hero-01/case", headers=headers)
    assert response.status_code == 403, response.text
    assert "suggestedworkup" not in response.text.lower()


def test_tc157_marcus_workup_is_worded_as_a_suggestion_with_no_action(
    client: TestClient,
) -> None:
    case = _case(client, "synth-hero-01")
    assert case["disclaimer"]
    _assert_suggestion_only(case)
    assert "orders" not in case and "appointments" not in case and "billing" not in case


def test_tc158_priyas_workup_is_worded_as_a_suggestion_with_no_action(
    client: TestClient,
) -> None:
    case = _case(client, "synth-hero-02")
    _assert_suggestion_only(case)
    for item in _workup(case):
        assert (item["reason"] or "").strip(), item


def test_tc160_hannahs_workup_recommends_imaging_review_no_treatment_change_no_biologics(
    client: TestClient,
) -> None:
    case = _case(client, "synth-hero-03", HANNAH_CLINICIAN)
    items = _workup(case)
    _assert_suggestion_only(case)
    review = [
        i
        for i in items
        if "rheumatolog" in i["text"].lower()
        and ("imaging" in i["text"].lower() or "mri" in i["text"].lower())
    ]
    assert review, [i["text"] for i in items]
    reason = (review[0]["reason"] or "").lower()
    assert "mri" in reason or "sclerosis" in reason or "edema" in reason or "iliac" in reason
    for item in items:
        text = json.dumps(item).lower()
        for word in BIOLOGICS:
            assert word not in text, text
        first = item["text"].strip().lower().split()[0]
        assert first not in ("start", "switch", "stop", "change", "increase", "prescribe")
