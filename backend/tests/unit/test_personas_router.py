from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tests.unit.test_persona_loader import _write


def test_ac005_lists_six_heroes_and_two_roles(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _write(tmp_path)
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))
    body = client.get("/personas").json()
    assert [p["synthHeroId"] for p in body["patients"]] == [f"synth-hero-0{i}" for i in range(1, 7)]
    assert [p["name"] for p in body["patients"]][0] == "Marcus"
    assert all(p["available"] for p in body["patients"])
    assert len(body["roles"]) == 2


def test_ac007_lists_unavailable_persona_with_reason(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _write(tmp_path, skip="synth-hero-06")
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))
    patients = client.get("/personas").json()["patients"]
    dana = patients[5]
    assert dana["available"] is False and "missing" in dana["unavailableReason"]
    assert all(p["available"] for p in patients[:5])
