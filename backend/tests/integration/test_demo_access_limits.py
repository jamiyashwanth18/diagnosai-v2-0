"""US-026: demo access stays within the persona picker (no passwords, patient limits)."""

from fastapi.testclient import TestClient

HERO1 = "synth-hero-01"
HERO2 = "synth-hero-02"
PATEL = "clinician-patel"


def _login(client: TestClient, persona: str) -> tuple[dict, dict]:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    body = response.json()
    tok = body["token"]
    return {"Authorization": f"Bearer {tok}"}, body


def test_tc235_persona_list_is_open_and_offers_only_personas(client: TestClient) -> None:
    response = client.get("/personas")
    assert response.status_code == 200, response.text
    body = response.json()
    ids = {p["synthHeroId"] for p in body["patients"]}
    assert ids == {f"synth-hero-0{i}" for i in range(1, 7)}
    assert len(body["patients"]) == 6
    assert len(body["roles"]) == 2
    by_role = {r["key"]: r for r in body["roles"]}
    assert set(by_role) == {"clinician-patel", "clinician-chen"}
    assert "Dr. Patel" in by_role["clinician-patel"]["label"]
    assert "PCP" in by_role["clinician-patel"]["label"]
    assert "Dr. Chen" in by_role["clinician-chen"]["label"]
    assert "rheumatologist" in by_role["clinician-chen"]["label"]
    assert "password" not in response.text.lower()


def test_tc236_patient_persona_starts_a_session_with_no_password(client: TestClient) -> None:
    headers, body = _login(client, HERO1)
    assert body["token"]
    assert body["role"] == "patient"
    assert "password" not in json_text(body)
    current = client.get("/sessions/current", headers=headers)
    assert current.status_code == 200, current.text
    now = current.json()
    assert now["persona"] == HERO1
    assert now["role"] == "patient"


def json_text(value: object) -> str:
    return str(value).lower()


def test_tc237_clinician_login_stub_needs_no_password(client: TestClient) -> None:
    headers, body = _login(client, PATEL)
    assert body["token"]
    assert body["role"] == "clinician"
    assert not body.get("patient")
    assert "password" not in json_text(body)
    current = client.get("/sessions/current", headers=headers)
    assert current.status_code == 200, current.text
    now = current.json()
    assert now["persona"] == PATEL
    assert now["role"] == "clinician"


def test_tc238_sign_in_without_a_persona_is_rejected(client: TestClient) -> None:
    response = client.post("/sessions", json={})
    assert response.status_code == 422, response.text
    assert "token" not in response.json()


def test_tc239_current_session_needs_a_token(client: TestClient) -> None:
    response = client.get("/sessions/current")
    assert response.status_code == 401, response.text


def test_tc242_patient_persona_reads_own_timeline(client: TestClient) -> None:
    headers, body = _login(client, HERO1)
    assert body["role"] == "patient"
    pid = body["patient"]
    response = client.get(f"/patients/{pid}/timeline", headers=headers)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["patientName"] == "Maya Torres"
    hits = [
        i
        for i in data["items"]
        if i["itemDate"] == "2022-02-14" and "lower back pain visit" in json_text(i)
    ]
    assert hits


def test_tc243_patient_persona_refused_another_patients_timeline(client: TestClient) -> None:
    _, other = _login(client, HERO2)
    other_id = other["patient"]
    headers, _ = _login(client, HERO1)
    response = client.get(f"/patients/{other_id}/timeline", headers=headers)
    assert response.status_code == 403, response.text
    assert "knee x-ray" not in response.text.lower()


def test_tc244_patient_persona_refused_the_clinician_patient_list(client: TestClient) -> None:
    headers, body = _login(client, HERO1)
    assert body["role"] == "patient"
    response = client.get("/clinician/patients", headers=headers)
    assert response.status_code == 403, response.text
    assert "synth-hero-02" not in response.text


def test_tc245_patient_persona_refused_a_case_summary_even_their_own(
    client: TestClient,
) -> None:
    headers, body = _login(client, HERO1)
    pid = body["patient"]
    response = client.get(f"/clinician/patients/{pid}/case", headers=headers)
    assert response.status_code == 403, response.text
    text = response.text.lower()
    assert "tierblock" not in text
    assert "topevidence" not in text


def test_tc246_timeline_refused_without_a_token(client: TestClient) -> None:
    _, body = _login(client, HERO1)
    pid = body["patient"]
    response = client.get(f"/patients/{pid}/timeline")
    assert response.status_code == 401, response.text
    assert "items" not in response.json()


def test_tc247_switching_persona_removes_the_previous_personas_access(
    client: TestClient,
) -> None:
    headers, body = _login(client, HERO1)
    pid = body["patient"]
    own = client.get(f"/patients/{pid}/timeline", headers=headers)
    assert own.status_code == 200, own.text
    assert own.json()["patientName"] == "Maya Torres"
    assert client.delete("/sessions/current", headers=headers).status_code == 204
    after = client.get(f"/patients/{pid}/timeline", headers=headers)
    assert after.status_code == 401, after.text
    assert "items" not in after.json()
