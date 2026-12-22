"""US-009: opening a timeline item from an evidence item (focus)."""

from fastapi.testclient import TestClient

CLINICIAN = "clinician-patel"
MARCUS = "synth-hero-01"
HANNAH = "synth-hero-03"


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _top(client: TestClient, headers: dict, patient: str) -> list[dict]:
    response = client.get(f"/clinician/patients/{patient}/case", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()["topEvidence"]


def _on(top: list[dict], date: str) -> list[dict]:
    return [e for e in top if e["date"] == date]


def _open(client: TestClient, headers: dict, patient: str, item_id: str, order: str) -> dict:
    response = client.get(
        f"/patients/{patient}/timeline",
        headers=headers,
        params={"order": order, "focus": item_id},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    focused = [i for i in body["items"] if i["focused"]]
    assert len(focused) == 1
    assert focused[0]["id"] == item_id
    assert sum(i["id"] == item_id for i in body["items"]) == 1
    return focused[0]


def test_tc197_evidence_item_points_to_a_timeline_entry_that_opens_at_that_record(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    top = _top(client, headers, MARCUS)
    assert len(top) == 5
    for ev in top:
        assert ev["timelineItemId"]
    mri = _on(top, "2023-05-02")
    assert len(mri) == 1
    focused = _open(client, headers, MARCUS, mri[0]["timelineItemId"], "desc")
    assert focused["itemDate"] == "2023-05-02"


def test_tc198_claim_and_fhir_record_of_the_same_visit_each_open_their_own_entry(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    top = _top(client, headers, HANNAH)
    assert len(top) == 4
    visit = _on(top, "2024-05-08")
    assert len(visit) == 2
    assert visit[0]["timelineItemId"] != visit[1]["timelineItemId"]
    focused = [_open(client, headers, HANNAH, e["timelineItemId"], "desc") for e in visit]
    assert focused[0]["id"] != focused[1]["id"]
    assert sum("claim" in f["sourceTag"].lower() for f in focused) == 1


def test_tc199_timeline_with_a_focus_is_refused_without_a_session(client: TestClient) -> None:
    response = client.get(
        f"/patients/{MARCUS}/timeline",
        params={"focus": "tl-synth-hero-01-mri-2023-05-02", "order": "desc"},
    )
    assert response.status_code == 401, response.text
    assert "items" not in response.json()


def test_tc200_timeline_for_a_patient_that_does_not_exist(client: TestClient) -> None:
    headers = _login(client, CLINICIAN)
    response = client.get("/patients/P-9999/timeline", headers=headers, params={"order": "desc"})
    assert response.status_code == 404, response.text
    assert "items" not in response.json()


def test_tc201_focus_on_an_entry_that_does_not_exist_is_rejected_for_a_real_patient(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    ok = client.get(f"/patients/{MARCUS}/timeline", headers=headers, params={"order": "desc"})
    assert ok.status_code == 200, ok.text
    assert ok.json()["items"]
    response = client.get(
        f"/patients/{MARCUS}/timeline",
        headers=headers,
        params={"order": "desc", "focus": "item-not-real"},
    )
    assert response.status_code == 404, response.text
    assert "items" not in response.json()


def test_tc204_target_entry_has_the_same_date_and_source_tag_as_each_top_evidence_item(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    top = _top(client, headers, MARCUS)
    assert len(top) == 5
    dates = {e["date"] for e in top}
    assert dates == {"2023-03-14", "2023-03-21", "2023-04-03", "2023-05-02", "2023-08-09"}
    for ev in top:
        focused = _open(client, headers, MARCUS, ev["timelineItemId"], "asc")
        assert focused["itemDate"] == ev["date"]
        assert focused["sourceTag"] == ev["source"]


def test_tc205_claim_and_fhir_record_of_one_visit_keep_their_own_source_tags(
    client: TestClient,
) -> None:
    headers = _login(client, CLINICIAN)
    top = _top(client, headers, HANNAH)
    visit = _on(top, "2024-05-08")
    assert len(visit) == 2
    assert visit[0]["source"] != visit[1]["source"]
    focused = []
    for ev in visit:
        item = _open(client, headers, HANNAH, ev["timelineItemId"], "asc")
        assert item["itemDate"] == "2024-05-08"
        assert item["sourceTag"] == ev["source"]
        focused.append(item)
    assert focused[0]["sourceTag"] != focused[1]["sourceTag"]


def test_tc206_case_summary_with_evidence_is_refused_without_a_session(
    client: TestClient,
) -> None:
    response = client.get(f"/clinician/patients/{MARCUS}/case")
    assert response.status_code == 401, response.text
    assert "topevidence" not in response.text.lower()


def test_tc207_patient_persona_cannot_read_evidence_items(client: TestClient) -> None:
    headers = _login(client, MARCUS)
    response = client.get(f"/clinician/patients/{MARCUS}/case", headers=headers)
    assert response.status_code == 403, response.text
    assert "topevidence" not in response.text.lower()
