"""US-024: provisional code lists of the axSpA condition pack (GET /clinician/condition-packs/axspa/code-lists)."""

import copy

import pytest
from fastapi.testclient import TestClient

URL = "/clinician/condition-packs/axspa/code-lists"
LABEL = "pending clinical review"


def _session(client: TestClient, persona: str, role: str) -> dict[str, str]:
    created = client.post("/sessions", json={"persona": persona})
    assert created.status_code in (200, 201), created.text
    body = created.json()
    assert body["role"] == role
    tok = body["token"]
    return {"Authorization": f"Bearer {tok}"}


def _lists_of(body: dict, system: str) -> list[dict]:
    return [c for c in body["codeLists"] if c["system"] == system]


def _all_codes(body: dict, system: str) -> set[str]:
    return {code for c in _lists_of(body, system) for code in c["codes"]}


def test_tc221_clinician_reads_code_lists_and_every_list_is_labelled_pending_clinical_review(
    client: TestClient,
) -> None:
    headers = _session(client, "clinician-chen", "clinician")
    response = client.get(URL, headers=headers)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["version"]
    assert len(body["codeLists"]) >= 2
    assert _lists_of(body, "ICD-10")
    assert _lists_of(body, "LOINC")
    for code_list in body["codeLists"]:
        assert code_list["reviewStatus"] == LABEL
        assert code_list["codes"]
    assert {"M45", "M46.1", "H20.0"} <= _all_codes(body, "ICD-10")
    assert "1988-5" in _all_codes(body, "LOINC")


def test_tc222_code_lists_are_refused_when_not_signed_in(client: TestClient) -> None:
    response = client.get(URL)
    assert response.status_code == 401, response.text
    assert "codeLists" not in response.json()


def test_tc223_patient_persona_cannot_read_the_code_lists(client: TestClient) -> None:
    headers = _session(client, "synth-hero-01", "patient")
    response = client.get(URL, headers=headers)
    assert response.status_code == 403, response.text
    assert "codeLists" not in response.json()


def test_tc225_a_saved_change_to_a_code_list_is_read_from_the_one_place(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The change is made in the single code store (the data the app loads), not in logic.
    from app.rules import codes as codes_module

    real_load = codes_module.load_codes

    def changed_load(*args, **kwargs):  # type: ignore[no-untyped-def]
        data = copy.deepcopy(real_load(*args, **kwargs))
        for code_list in data["code_lists"].values():
            if "M45" in code_list.get("codes", []):
                code_list["codes"].append("L40.5")
        return data

    monkeypatch.setattr(codes_module, "load_codes", changed_load)

    headers = _session(client, "clinician-chen", "clinician")
    response = client.get(URL, headers=headers)
    assert response.status_code == 200, response.text
    body = response.json()
    assert {"M45", "M46.1", "H20.0", "L40.5"} <= _all_codes(body, "ICD-10")
    assert "1988-5" in _all_codes(body, "LOINC")
    for code_list in body["codeLists"]:
        assert code_list["reviewStatus"] == LABEL


def test_tc248_patient_persona_refused_the_axspa_code_lists_page(client: TestClient) -> None:
    headers = _session(client, "synth-hero-01", "patient")
    response = client.get(URL, headers=headers)
    assert response.status_code == 403, response.text
    assert "codeLists" not in response.json()
