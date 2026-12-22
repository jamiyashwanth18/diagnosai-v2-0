"""US-007: every timeline item carries exactly one source tag."""

from fastapi.testclient import TestClient

PATIENT = "synth-hero-01"
CLIN = "clinician-chen"
RECORD = "Record"
CLAIM = "Insurance claim"


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _items(client: TestClient, headers: dict, order: str) -> list[dict]:
    response = client.get(f"/patients/{PATIENT}/timeline", headers=headers, params={"order": order})
    assert response.status_code == 200, response.text
    return response.json()["items"]


def _find(items: list[dict], date: str, needle: str | None = None) -> dict:
    hits = [
        i for i in items if i["itemDate"] == date and (needle is None or needle in str(i).lower())
    ]
    assert hits, f"no item on {date} with {needle}"
    return hits[0]


def _assert_one_tag(items: list[dict]) -> None:
    assert items
    for item in items:
        tag = item.get("sourceTag")
        assert isinstance(tag, str), item
        assert tag in (RECORD, CLAIM), item


def test_tc178_items_from_a_fhir_bundle_carry_the_tag_record(client: TestClient) -> None:
    headers = _login(client, PATIENT)
    items = _items(client, headers, "desc")
    visit = _find(items, "2023-03-14", "riverside clinic")
    mri = _find(items, "2023-05-02")
    assert visit["sourceTag"] == RECORD
    assert mri["sourceTag"] == RECORD
    assert client.get("/sessions/current", headers=headers).status_code == 200


def test_tc180_items_from_a_claim_carry_the_tag_insurance_claim(client: TestClient) -> None:
    headers = _login(client, PATIENT)
    items = _items(client, headers, "asc")
    claim = _find(items, "2023-04-03", "naproxen")
    assert claim["sourceTag"] == CLAIM
    assert claim["sourceTag"] != RECORD
    assert client.get("/sessions/current", headers=headers).status_code == 200


def test_tc182_every_timeline_item_has_exactly_one_source_tag(client: TestClient) -> None:
    headers = _login(client, PATIENT)
    asc = _items(client, headers, "asc")
    _assert_one_tag(asc)
    assert _find(asc, "2023-03-14", "riverside clinic")["sourceTag"] == RECORD
    assert _find(asc, "2023-04-03", "naproxen")["sourceTag"] == CLAIM
    assert _find(asc, "2023-05-02")["sourceTag"] == RECORD
    desc = _items(client, headers, "desc")
    _assert_one_tag(desc)
    assert [i["id"] for i in desc] == [i["id"] for i in reversed(asc)] or {
        i["id"] for i in desc
    } == {i["id"] for i in asc}
    tags = {i["id"]: i["sourceTag"] for i in asc}
    for item in desc:
        assert item["sourceTag"] == tags[item["id"]]
    assert client.get("/sessions/current", headers=headers).status_code == 200


def test_tc183_a_clinician_sees_the_same_single_tag_on_every_item(client: TestClient) -> None:
    patient_items = _items(client, _login(client, PATIENT), "desc")
    headers = _login(client, CLIN)
    items = _items(client, headers, "desc")
    _assert_one_tag(items)
    assert _find(items, "2023-04-03", "naproxen")["sourceTag"] == CLAIM
    assert _find(items, "2023-03-14", "riverside clinic")["sourceTag"] == RECORD
    assert _find(items, "2023-05-02")["sourceTag"] == RECORD
    expected = {i["id"]: i["sourceTag"] for i in patient_items}
    for item in items:
        assert item["sourceTag"] == expected[item["id"]]
