"""US-002: the persona picker list (GET /personas)."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

HEROES = {
    "synth-hero-01": "Marcus",
    "synth-hero-02": "Priya",
    "synth-hero-03": "Hannah",
    "synth-hero-04": "Maya",
    "synth-hero-05": "Luis",
    "synth-hero-06": "Dana",
}

CSV = "date,provider,diagnosis_code,type\n2024-01-05,Clinic A,M54.5,visit\n"


def _bundle(hero_id: str) -> dict:
    return {
        "resourceType": "Bundle",
        "type": "collection",
        "entry": [
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": hero_id,
                    "gender": "male",
                    "birthDate": "1990-02-03",
                }
            },
            {
                "resource": {
                    "resourceType": "Condition",
                    "id": f"{hero_id}-c1",
                    "subject": {"reference": f"Patient/{hero_id}"},
                    "code": {"text": "Back pain"},
                    "recordedDate": "2024-01-05",
                }
            },
        ],
    }


def _write_set(folder: Path, monkeypatch: pytest.MonkeyPatch, skip: tuple[str, ...] = ()) -> None:
    """The data set persona-set-complete, minus the files named in skip."""
    for hero_id in HEROES:
        bundle = f"{hero_id}-bundle.json"
        claims = f"{hero_id}-claims.csv"
        if bundle not in skip:
            (folder / bundle).write_text(json.dumps(_bundle(hero_id)))
        if claims not in skip:
            (folder / claims).write_text(CSV)
    monkeypatch.setenv("PERSONA_DATA_DIR", str(folder))


def _by_id(client: TestClient) -> dict:
    response = client.get("/personas")
    assert response.status_code == 200, response.text
    patients = response.json()["patients"]
    assert len(patients) == 6
    by_id = {p["synthHeroId"]: p for p in patients}
    assert set(by_id) == set(HEROES)
    for hero_id, name in HEROES.items():
        assert by_id[hero_id]["name"] == name
    return by_id


def test_tc001_persona_list_returns_exactly_six_hero_personas(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_set(tmp_path, monkeypatch)
    by_id = _by_id(client)
    for patient in by_id.values():
        assert patient["available"] is True
        assert not patient.get("unavailableReason")

    # A second call returns the same six entries.
    assert _by_id(client) == by_id


def test_tc009_missing_persona_files_mark_only_that_persona_unavailable(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_set(
        tmp_path,
        monkeypatch,
        skip=("synth-hero-06-bundle.json", "synth-hero-06-claims.csv"),
    )
    by_id = _by_id(client)
    dana = by_id["synth-hero-06"]
    assert dana["available"] is False
    assert "missing" in dana["unavailableReason"].lower()
    for hero_id, patient in by_id.items():
        if hero_id != "synth-hero-06":
            assert patient["available"] is True
            assert not patient.get("unavailableReason")


def test_tc010_invalid_persona_file_marks_only_that_persona_unavailable(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_set(tmp_path, monkeypatch)
    cut_off = json.dumps(_bundle("synth-hero-05"))[:60]
    (tmp_path / "synth-hero-05-bundle.json").write_text(cut_off)
    by_id = _by_id(client)
    luis = by_id["synth-hero-05"]
    assert luis["available"] is False
    assert "invalid" in luis["unavailableReason"].lower()
    for hero_id, patient in by_id.items():
        if hero_id != "synth-hero-05":
            assert patient["available"] is True
