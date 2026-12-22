from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.personas.loader import CLINICIANS
from tests.unit.test_persona_loader import _write


def test_ac001_ac003_seed_holds_six_heroes_and_two_clinicians(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _write(tmp_path)
    monkeypatch.setenv("PERSONA_DATA_DIR", str(tmp_path))
    body = client.get("/personas").json()
    assert len(body["patients"]) == 6
    assert [r["key"] for r in body["roles"]] == [key for key, _ in CLINICIANS]
    assert [r["key"] for r in body["roles"]] == ["clinician-patel", "clinician-chen"]
