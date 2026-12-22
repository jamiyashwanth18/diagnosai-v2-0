"""US-019: criteria statuses (met, not met, missing data) on GET /clinician/patients/{patient_id}/case."""

from fastapi.testclient import TestClient

CHEN = "clinician-chen"
STATUSES = {"met", "not_met", "missing_data"}


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _criteria(client: TestClient, patient_id: str) -> list[dict]:
    headers = _login(client, CHEN)
    response = client.get(f"/clinician/patients/{patient_id}/case", headers=headers)
    assert response.status_code == 200, response.text
    criteria = response.json()["criteria"]
    assert criteria
    return criteria


def _find(criteria: list[dict], *words: str) -> list[dict]:
    found = [
        c
        for c in criteria
        if any(w in (c["criterionKey"] + " " + c["label"]).lower() for w in words)
    ]
    assert found, f"no criterion matches {words}"
    return found


def _assert_all_have_status(criteria: list[dict]) -> None:
    for c in criteria:
        assert c["status"] in STATUSES, c
        assert (c["status"] == "met") == bool(c["met"]), c


def _assert_met_has_source(c: dict) -> None:
    assert c["status"] == "met"
    assert c["cited"], c
    for item in c["cited"]:
        assert item.get("timelineItemId") or item.get("source"), c


def test_tc144_every_criterion_has_a_status_and_met_items_carry_a_source(
    client: TestClient,
) -> None:
    criteria = _criteria(client, "synth-rule-01")
    _assert_all_have_status(criteria)
    for c in criteria:
        if c["status"] == "met":
            _assert_met_has_source(c)
    for words in (("chronic",), ("inflammatory",), ("hla",)):
        group = _find(criteria, *words)
        assert any(c["status"] == "met" for c in group), words
    sources = []
    for words in (("chronic",), ("inflammatory",), ("hla",)):
        met = [c for c in _find(criteria, *words) if c["status"] == "met"][0]
        sources.append(str(met["cited"]))
    assert len(set(sources)) == 3


def test_tc145_a_criterion_that_is_not_satisfied_is_marked_not_met(client: TestClient) -> None:
    criteria = _criteria(client, "synth-rule-02")
    _assert_all_have_status(criteria)
    chronic = _find(criteria, "chronic")
    assert any(c["status"] == "not_met" for c in chronic)
    assert not any(c["status"] == "met" for c in chronic)
    hla = [c for c in _find(criteria, "hla") if c["status"] == "met"]
    assert hla
    _assert_met_has_source(hla[0])
    assert "2024-05-28" in str(hla[0]["cited"])


def test_tc146_criteria_are_refused_without_a_session(client: TestClient) -> None:
    response = client.get("/clinician/patients/synth-rule-01/case")
    assert response.status_code == 401, response.text
    assert "criteria" not in response.text.lower()


def test_tc147_a_patient_persona_cannot_read_the_criteria(client: TestClient) -> None:
    headers = _login(client, "synth-hero-01")
    response = client.get("/clinician/patients/synth-rule-01/case", headers=headers)
    assert response.status_code == 403, response.text
    assert "criteria" not in response.text.lower()


def test_tc150_unreachable_data_gives_missing_data_not_not_met(client: TestClient) -> None:
    criteria = _criteria(client, "synth-rule-07")
    _assert_all_have_status(criteria)
    hla = _find(criteria, "hla")
    assert any(c["status"] == "missing_data" for c in hla)
    assert not any(c["status"] == "not_met" for c in hla)
    imaging = _find(criteria, "sacroiliitis", "imaging")
    assert any(c["status"] == "missing_data" for c in imaging)
    assert not any(c["status"] == "not_met" for c in imaging)
    for words in (("chronic",), ("inflammatory",)):
        met = [c for c in _find(criteria, *words) if c["status"] == "met"]
        assert met, words
        _assert_met_has_source(met[0])


def test_tc151_a_negative_result_is_not_met_an_absent_result_is_missing_data(
    client: TestClient,
) -> None:
    criteria = _criteria(client, "synth-rule-08")
    _assert_all_have_status(criteria)
    hla = _find(criteria, "hla")
    assert any(c["status"] == "not_met" for c in hla)
    assert not any(c["status"] == "missing_data" for c in hla)
    imaging = _find(criteria, "sacroiliitis", "imaging")
    assert any(c["status"] == "missing_data" for c in imaging)
    assert not any(c["status"] == "not_met" for c in imaging)
