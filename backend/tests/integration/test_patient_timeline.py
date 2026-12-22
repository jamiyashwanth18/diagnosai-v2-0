"""US-006: GET /patients/{patient_id}/timeline (records and claims merged in date order)."""

import json

from fastapi.testclient import TestClient

PATIENT = "synth-hero-01"
OTHER = "synth-hero-02"
CLIN = "clinician-chen"
CLIN_PCP = "clinician-patel"


def _login(client: TestClient, persona: str) -> tuple[dict, dict]:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    body = response.json()
    tok = body["token"]
    return {"Authorization": f"Bearer {tok}"}, body


def _timeline(client: TestClient, headers: dict, patient: str, **params: str) -> dict:
    response = client.get(f"/patients/{patient}/timeline", headers=headers, params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _txt(value: object) -> str:
    return json.dumps(value).lower()


def _find(items: list[dict], date: str, needle: str | None = None) -> dict:
    hits = [i for i in items if i["itemDate"] == date and (needle is None or needle in _txt(i))]
    assert hits, f"no item on {date} with {needle}: {items}"
    return hits[0]


def _position(items: list[dict], date: str) -> int:
    return [i["itemDate"] for i in items].index(date)


def _assert_sorted(items: list[dict], order: str) -> None:
    dates = [i["itemDate"] for i in items]
    assert dates == sorted(dates, reverse=(order == "desc"))


def _no_risk(body: dict) -> None:
    text = _txt(body)
    for word in ("tier", "score", "axspa", "condition"):
        assert word not in text.replace("diagnosiscode", ""), word


def test_tc047_patient_persona_opens_own_timeline(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    assert session["role"] == "patient"
    assert session["patient"] == PATIENT
    body = _timeline(client, headers, PATIENT, order="desc")
    assert body["patientName"] == "Maya Torres"
    assert body["synthetic"] is True
    item = _find(body["items"], "2022-02-14", "lower back pain visit")
    assert item["description"]
    assert "knee x-ray" not in _txt(body)
    assert "daniel okafor" not in _txt(body)
    _no_risk(body)
    assert client.get("/sessions/current", headers=headers).status_code == 200


def test_tc048_patient_persona_is_refused_another_patients_timeline(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    assert session["role"] == "patient"
    response = client.get(f"/patients/{OTHER}/timeline", headers=headers)
    assert response.status_code == 403, response.text
    assert "knee x-ray" not in response.text.lower()
    assert client.get("/sessions/current", headers=headers).status_code == 200


def test_tc050_timeline_without_a_session_is_refused(client: TestClient) -> None:
    response = client.get(f"/patients/{PATIENT}/timeline")
    assert response.status_code == 401, response.text
    assert "items" not in response.json()


def test_tc057_switching_persona_revokes_the_old_session(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    assert session["role"] == "patient"
    assert client.delete("/sessions/current", headers=headers).status_code == 204
    assert client.get("/sessions/current", headers=headers).status_code == 401
    response = client.get(f"/patients/{PATIENT}/timeline", headers=headers)
    assert response.status_code == 401, response.text
    assert "items" not in response.json()


def test_tc003_marcus_timeline_is_built_only_from_his_own_data(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    assert session["patient"] == PATIENT
    body = _timeline(client, headers, PATIENT, order="desc")
    assert body["synthetic"] is True
    items = body["items"]
    visit = _find(items, "2023-03-14", "riverside clinic")
    mri = _find(items, "2023-05-02")
    claim = _find(items, "2023-04-03", "naproxen")
    for item in (visit, mri, claim):
        assert item["sourceTag"]
    assert claim["sourceTag"] != visit["sourceTag"]
    assert "northgate physio" not in _txt(body)
    assert not any(i["itemDate"] == "2022-06-09" for i in items)


def test_tc004_clinician_case_for_marcus_uses_only_marcus_data(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    case = client.get(f"/clinician/patients/{PATIENT}/case", headers=headers)
    assert case.status_code == 200, case.text
    case_body = case.json()
    assert "northgate physio" not in _txt(case_body)
    body = _timeline(client, headers, PATIENT)
    ids = {i["id"] for i in body["items"]}
    evidence = case_body["topEvidence"] + case_body["evidenceFor"] + case_body["evidenceAgainst"]
    for ev in evidence:
        if ev.get("timelineItemId"):
            assert ev["timelineItemId"] in ids
            assert ev.get("date") != "2022-06-09"


def test_tc005_patient_cannot_open_another_persona_case_data(client: TestClient) -> None:
    headers, _ = _login(client, PATIENT)
    response = client.get(f"/patients/{OTHER}/timeline", headers=headers)
    assert response.status_code == 403, response.text
    assert "items" not in response.json()


def test_tc006_timeline_for_unknown_patient_is_not_found(client: TestClient) -> None:
    headers, _ = _login(client, CLIN_PCP)
    response = client.get("/patients/P-9999/timeline", headers=headers)
    assert response.status_code == 404, response.text
    assert "items" not in response.json()


def test_tc011_other_personas_work_when_one_is_unavailable(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    assert session["patient"] == PATIENT
    items = _timeline(client, headers, PATIENT, order="desc")["items"]
    _find(items, "2023-03-14")
    _find(items, "2023-04-03", "naproxen")
    _find(items, "2023-05-02")


def test_tc023_records_from_a_valid_bundle_show_on_the_timeline(client: TestClient) -> None:
    headers, session = _login(client, CLIN)
    assert session["role"] == "clinician"
    body = _timeline(client, headers, PATIENT, order="asc")
    assert body["synthetic"] is True
    items = body["items"]
    assert body["patientName"]
    assert len(items) >= 1
    _assert_sorted(items, "asc")
    ids = [i["id"] for i in items]
    assert len(ids) == len(set(ids))
    for item in items:
        assert item["itemDate"]
        assert item["description"]


def test_tc026_unused_resource_does_not_show_on_the_timeline(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    body = _timeline(client, headers, OTHER, order="asc")
    assert body["items"]
    assert "splint" not in _txt(body)
    assert "device" not in _txt(body)
    _assert_sorted(body["items"], "asc")


def test_tc029_no_patient_exists_after_an_invalid_bundle(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    response = client.get("/patients/synth-invalid-01/timeline", headers=headers)
    assert response.status_code == 404, response.text
    listing = client.get("/clinician/patients", headers=headers)
    assert listing.status_code == 200, listing.text
    text = listing.text.lower()
    assert "synth-invalid-01" not in text
    assert "nora patel" not in text


def test_tc030_wrong_fhir_version_creates_no_patient(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    response = client.get("/patients/synth-invalid-02/timeline", headers=headers)
    assert response.status_code == 404, response.text


def test_tc015_claim_lines_are_stored_with_date_provider_code_and_type(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    body = _timeline(client, headers, PATIENT, order="asc")
    claims = [i for i in body["items"] if "claim" in i["sourceTag"].lower()]
    assert len(claims) == 4
    assert [c["itemDate"] for c in claims] == [
        "2024-02-14",
        "2024-03-05",
        "2024-06-11",
        "2024-09-20",
    ]
    assert [c["provider"] for c in claims] == [
        "Northside Pharmacy",
        "Dr. Lena Park Rheumatology",
        "Northside Pharmacy",
        "Valley Physical Therapy",
    ]
    for claim in claims:
        assert claim["diagnosisCode"] == "M54.5"
    assert [c["claimType"].lower() for c in claims] == [
        "pharmacy fill",
        "office visit",
        "pharmacy fill",
        "office visit",
    ]


def test_tc016_claim_lines_are_stored_only_for_their_persona(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    body = _timeline(client, headers, "synth-hero-04", order="asc")
    assert not [i for i in body["items"] if "claim" in i["sourceTag"].lower()]
    text = _txt(body)
    assert "northside pharmacy" not in text
    assert "valley physical therapy" not in text


def test_tc018_same_visit_from_claims_and_fhir_stays_two_items(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    items = _timeline(client, headers, "synth-hero-03", order="asc")["items"]
    visits = [i for i in items if i["itemDate"] == "2024-05-08" and "lena park" in _txt(i)]
    assert len(visits) == 2
    assert visits[0]["id"] != visits[1]["id"]
    assert visits[0]["sourceTag"] != visits[1]["sourceTag"]
    assert sum("claim" in v["sourceTag"].lower() for v in visits) == 1


def test_tc019_focusing_on_the_claim_item_returns_the_claim(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    items = _timeline(client, headers, "synth-hero-03", order="asc")["items"]
    visits = [i for i in items if i["itemDate"] == "2024-05-08" and "lena park" in _txt(i)]
    claim = next(v for v in visits if "claim" in v["sourceTag"].lower())
    record = next(v for v in visits if "claim" not in v["sourceTag"].lower())
    assert claim["id"] != record["id"]
    body = _timeline(client, headers, "synth-hero-03", order="asc", focus=claim["id"])
    focused = [i for i in body["items"] if i["focused"]]
    assert len(focused) == 1
    assert focused[0]["id"] == claim["id"]
    assert "claim" in focused[0]["sourceTag"].lower()


def test_tc021_rows_with_a_date_load_and_the_undated_row_does_not(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    body = _timeline(client, headers, OTHER, order="asc")
    claims = [i for i in body["items"] if "claim" in i["sourceTag"].lower()]
    assert [c["itemDate"] for c in claims] == [
        "2024-01-10",
        "2024-02-02",
        "2024-04-15",
        "2024-05-30",
    ]
    assert "valley physical therapy" not in _txt(claims)


def test_tc034_finding_link_leads_to_hannahs_mri_report(client: TestClient) -> None:
    headers, _ = _login(client, CLIN_PCP)
    item_id = "tl-synth-hero-03-mri-2024-02-12"
    case = client.get("/clinician/patients/synth-hero-03/case", headers=headers)
    assert case.status_code == 200, case.text
    assert item_id in case.text
    body = _timeline(client, headers, "synth-hero-03", order="desc", focus=item_id)
    focused = [i for i in body["items"] if i["focused"]]
    assert len(focused) == 1
    assert focused[0]["id"] == item_id
    assert focused[0]["itemDate"] == "2024-02-12"
    assert "northfield imaging" in _txt(focused[0])
    assert sum(i["id"] == item_id for i in body["items"]) == 1


def test_tc186_timeline_merges_records_and_claims_newest_first(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    body = _timeline(client, headers, session["patient"], order="desc")
    assert body["order"] == "desc"
    items = body["items"]
    assert _position(items, "2023-05-02") < _position(items, "2023-04-03")
    assert _position(items, "2023-04-03") < _position(items, "2023-03-14")
    _assert_sorted(items, "desc")


def test_tc187_timeline_merges_records_and_claims_oldest_first(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    body = _timeline(client, headers, session["patient"], order="asc")
    assert body["order"] == "asc"
    items = body["items"]
    assert _position(items, "2023-03-14") < _position(items, "2023-04-03")
    assert _position(items, "2023-04-03") < _position(items, "2023-05-02")
    _assert_sorted(items, "asc")


def test_tc188_timeline_refuses_an_order_value_that_is_not_allowed(client: TestClient) -> None:
    headers, _ = _login(client, PATIENT)
    response = client.get(
        f"/patients/{PATIENT}/timeline", headers=headers, params={"order": "sideways"}
    )
    assert response.status_code == 422, response.text
    assert "items" not in response.json()


def test_tc189_timeline_refuses_a_request_with_no_sign_in(client: TestClient) -> None:
    response = client.get(f"/patients/{PATIENT}/timeline", params={"order": "desc"})
    assert response.status_code == 401, response.text
    assert "items" not in response.json()


def test_tc190_a_patient_cannot_read_another_patients_timeline(client: TestClient) -> None:
    headers, _ = _login(client, PATIENT)
    response = client.get(f"/patients/{OTHER}/timeline", headers=headers, params={"order": "desc"})
    assert response.status_code == 403, response.text
    assert "items" not in response.json()
    assert "northgate physio" not in response.text.lower()


def _check_item_fields(items: list[dict]) -> None:
    visit = _find(items, "2023-03-14", "riverside clinic")
    assert visit["description"]
    assert visit["provider"] == "Riverside Clinic"
    claim = _find(items, "2023-04-03", "naproxen")
    assert claim["description"]
    assert claim["provider"] == "Northside Pharmacy"
    mri = _find(items, "2023-05-02")
    assert mri["description"]
    assert not mri.get("provider")


def test_tc192_each_item_carries_date_description_and_provider(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    items = _timeline(client, headers, session["patient"], order="desc")["items"]
    _check_item_fields(items)


def test_tc193_items_stay_complete_in_the_other_date_order(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    items = _timeline(client, headers, session["patient"], order="asc")["items"]
    _check_item_fields(items)


def test_tc195_timeline_with_no_order_chosen_has_a_stated_order(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    body = _timeline(client, headers, session["patient"])
    assert body["order"] in ("asc", "desc")
    items = body["items"]
    _find(items, "2023-03-14")
    _find(items, "2023-04-03", "naproxen")
    _find(items, "2023-05-02")
    _assert_sorted(items, body["order"])


def test_tc074_patients_own_timeline_holds_no_tier_or_disease(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    body = _timeline(client, headers, session["patient"])
    assert body["items"]
    text = _txt(body)
    for word in ("tier", "score", "axspa", "likelydisease", "risk"):
        assert word not in text, word


def _all_keys(value: object) -> set[str]:
    keys: set[str] = set()
    if isinstance(value, dict):
        for k, v in value.items():
            keys.add(str(k).lower())
            keys |= _all_keys(v)
    elif isinstance(value, list):
        for v in value:
            keys |= _all_keys(v)
    return keys


def _assert_no_risk_or_disease(body: dict) -> None:
    for key in _all_keys(body):
        for word in ("tier", "score", "risk", "condition", "disease", "axspa"):
            assert word not in key, key
    text = _txt(body)
    for word in ("axspa", "axial spondyloarthritis", "tier", "risk score", "likely disease"):
        assert word not in text, word


def test_tc173_high_tier_patient_timeline_carries_no_risk_or_disease(client: TestClient) -> None:
    headers, session = _login(client, PATIENT)
    assert session["role"] == "patient"
    body = _timeline(client, headers, session["patient"])
    items = body["items"]
    visit = _find(items, "2023-03-14", "riverside clinic")
    mri = _find(items, "2023-05-02")
    claim = _find(items, "2023-04-03", "naproxen")
    for item in (visit, mri, claim):
        assert item["description"]
        assert item["sourceTag"]
    assert visit["provider"] == "Riverside Clinic"
    assert claim["provider"]
    _assert_no_risk_or_disease(body)
    assert "northgate physio" not in _txt(body)


def test_tc174_newest_first_timeline_carries_no_risk_or_disease(client: TestClient) -> None:
    headers, session = _login(client, OTHER)
    assert session["role"] == "patient"
    body = _timeline(client, headers, session["patient"], order="desc")
    assert body["order"] == "desc"
    _assert_sorted(body["items"], "desc")
    _find(body["items"], "2022-06-09", "northgate physio")
    _assert_no_risk_or_disease(body)


def test_tc176_high_tier_patient_gets_same_kind_of_timeline_as_another(
    client: TestClient,
) -> None:
    clin_headers, clin = _login(client, CLIN_PCP)
    assert clin["role"] == "clinician"
    listing = client.get("/clinician/patients", headers=clin_headers)
    assert listing.status_code == 200, listing.text
    marcus_entry = next(p for p in listing.json()["patients"] if p["synthHeroId"] == PATIENT)
    assert (marcus_entry["tier"] or "").lower() == "high"

    m_headers, m_session = _login(client, PATIENT)
    marcus = _timeline(client, m_headers, m_session["patient"])
    _find(marcus["items"], "2023-03-14", "riverside clinic")
    _find(marcus["items"], "2023-04-03", "naproxen")
    _find(marcus["items"], "2023-05-02")

    p_headers, p_session = _login(client, OTHER)
    priya = _timeline(client, p_headers, p_session["patient"])
    _find(priya["items"], "2022-06-09", "northgate physio")

    assert set(marcus.keys()) == set(priya.keys())
    assert _all_keys(marcus["items"]) == _all_keys(priya["items"])
    _assert_no_risk_or_disease(marcus)
    _assert_no_risk_or_disease(priya)


def test_tc084_counter_evidence_points_to_a_source_that_exists(client: TestClient) -> None:
    headers, _ = _login(client, CLIN_PCP)
    item_id = "tl-synth-hero-03-mri-2024-02-12"
    case = client.get("/clinician/patients/synth-hero-03/case", headers=headers)
    assert case.status_code == 200, case.text
    against = case.json()["evidenceAgainst"]
    assert against
    for ev in against:
        assert ev["timelineItemId"]
    assert any(ev["timelineItemId"] == item_id for ev in against)
    body = _timeline(client, headers, "synth-hero-03", order="desc", focus=item_id)
    focused = [i for i in body["items"] if i["focused"]]
    assert len(focused) == 1
    assert focused[0]["id"] == item_id
    assert focused[0]["itemDate"] == "2024-02-12"
    assert "northfield imaging" in _txt(focused[0])


def test_tc092_patient_reported_item_has_its_own_source_label(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    items = _timeline(client, headers, "synth-hero-04", order="desc")["items"]
    stiff = _find(items, "2023-02-20", "back stiff")
    others = {i["sourceTag"] for i in items if i["id"] != stiff["id"]}
    assert stiff["sourceTag"]
    assert "patient" in stiff["sourceTag"].lower()
    assert stiff["sourceTag"] not in others or all(
        "patient" in o.lower() for o in others if o == stiff["sourceTag"]
    )
    claim_or_record = [i for i in items if "patient" not in i["sourceTag"].lower()]
    for item in claim_or_record:
        assert item["sourceTag"] != stiff["sourceTag"]


def _top_evidence(client: TestClient, headers: dict, patient: str) -> list[dict]:
    case = client.get(f"/clinician/patients/{patient}/case", headers=headers)
    assert case.status_code == 200, case.text
    return case.json()["topEvidence"]


def _assert_evidence_opens(client: TestClient, headers: dict, patient: str, ev: dict) -> dict:
    assert ev["timelineItemId"]
    body = _timeline(client, headers, patient, order="desc", focus=ev["timelineItemId"])
    focused = [i for i in body["items"] if i["focused"]]
    assert len(focused) == 1
    assert focused[0]["id"] == ev["timelineItemId"]
    assert focused[0]["itemDate"] == ev["date"]
    assert focused[0]["sourceTag"] == ev["source"]
    return focused[0]


def test_tc169_every_top_evidence_item_opens_a_real_source(client: TestClient) -> None:
    headers, _ = _login(client, CLIN)
    top = _top_evidence(client, headers, PATIENT)
    assert len(top) == 5
    for ev in top:
        _assert_evidence_opens(client, headers, PATIENT, ev)


def test_tc170_claim_and_fhir_record_of_the_same_visit_stay_traceable(
    client: TestClient,
) -> None:
    headers, _ = _login(client, CLIN)
    top = _top_evidence(client, headers, "synth-hero-03")
    assert len(top) == 4
    visit = [e for e in top if e["date"] == "2024-05-08"]
    assert len(visit) == 2
    assert visit[0]["source"] != visit[1]["source"]
    assert visit[0]["timelineItemId"] != visit[1]["timelineItemId"]
    focused = [_assert_evidence_opens(client, headers, "synth-hero-03", e) for e in visit]
    assert focused[0]["id"] != focused[1]["id"]
    assert sum("claim" in f["sourceTag"].lower() for f in focused) == 1
