"""US-025: decision-support wording of the case summary and the patient list."""

import re

from fastapi.testclient import TestClient

CLINICIAN = "clinician-chen"
MARCUS = "synth-hero-01"
PRIYA = "synth-hero-02"
LUIS = "synth-hero-05"

DIAGNOSIS = re.compile(
    r"\b(has|have|had|is diagnosed with|was diagnosed with|diagnosed with|confirmed)\s+"
    r"(ax\s?spa|axial spondyloarthritis|ankylosing spondylitis)\b"
    r"|\b(patient|marcus|priya|luis)\s+(has|have)\s+ax\s?spa\b"
    r"|\bdiagnosis of ax\s?spa\b"
    r"|\bdiagnosed with\b",
    re.IGNORECASE,
)
ACTION = re.compile(r"(?<!in )\b(order|schedule|book|bill|prescribe|prescription)\b", re.IGNORECASE)
TREATMENT = re.compile(
    r"\b(biologics?|tnf|adalimumab|etanercept|infliximab|secukinumab|ixekizumab|"
    r"certolizumab|golimumab|prescribe|initiate|start (?:on|taking)|"
    r"stop taking|switch to|therapy plan|treatment plan|recommend(?:ed)? treatment)\b",
    re.IGNORECASE,
)


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    assert response.json()["role"] == "clinician"
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _case(client: TestClient, headers: dict, patient_id: str) -> dict:
    response = client.get(f"/clinician/patients/{patient_id}/case", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _suggestions(case: dict) -> list[str]:
    out = [case["tierBlock"]["reason"]]
    out.extend(case["summaryNotes"])
    out.extend(case["whatWeNeed"])
    for item in case["suggestedWorkup"]:
        out.append(item["text"])
        out.append(item["reason"])
    return [str(t) for t in out if t]


def _all_text(case: dict) -> list[str]:
    out = _suggestions(case)
    out.append(case["disclaimer"])
    if case.get("alternative"):
        out.append(case["alternative"])
    for item in case["topEvidence"] + case["evidenceFor"] + case["evidenceAgainst"]:
        out.append(str(item.get("label") or ""))
        out.append(str(item.get("source") or ""))
    for label in case["conflictingLabels"]:
        out.append(label["explanation"])
    return [t for t in out if t]


def _assert_no_match(pattern: re.Pattern, texts: list[str]) -> None:
    for text in texts:
        assert not pattern.search(text), text


def test_tc211_high_tier_case_offers_no_order_schedule_billing_or_prescribe_action(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    case = _case(client, headers, MARCUS)
    assert case["suggestedWorkup"]
    for item in case["suggestedWorkup"]:
        assert item["reason"].strip()
    _assert_no_match(ACTION, _suggestions(case))


def test_tc212_insufficient_history_case_offers_no_transactional_action(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    listing = client.get("/clinician/patients", headers=headers)
    assert listing.status_code == 200, listing.text
    patients = {p["synthHeroId"]: p for p in listing.json()["patients"]}
    assert len(patients) == 6
    luis = patients[LUIS]
    case = _case(client, headers, luis["patientId"])
    _assert_no_match(ACTION, _suggestions(case))


def test_tc215_high_tier_case_text_says_consider_and_never_says_patient_has_axspa(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    case = _case(client, headers, MARCUS)
    assert case["tierBlock"]["tier"] == "High"
    _assert_no_match(DIAGNOSIS, _all_text(case))
    disclaimer = case["disclaimer"].lower()
    assert "diagnos" in disclaimer
    assert "not" in disclaimer or "no " in disclaimer


def test_tc216_wording_stays_decision_support_when_negative_tests_are_present(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    listing = client.get("/clinician/patients", headers=headers)
    assert listing.status_code == 200, listing.text
    patients = listing.json()["patients"]
    assert len(patients) == 6
    reasons = [p["reason"] for p in patients]
    assert all(reasons)
    _assert_no_match(DIAGNOSIS, reasons)
    priya = [p for p in patients if p["synthHeroId"] == PRIYA][0]
    case = _case(client, headers, priya["patientId"])
    _assert_no_match(DIAGNOSIS, _all_text(case))


def test_tc219_high_tier_summary_recommends_no_treatment(client: TestClient) -> None:
    headers = _login(client, CLINICIAN)
    case = _case(client, headers, MARCUS)
    assert case["tierBlock"]["tier"] == "High"
    assert case["suggestedWorkup"]
    _assert_no_match(TREATMENT, _suggestions(case))
