"""US-015: content of GET /clinician/patients/{patient_id}/case for the hero and rule patients."""

import json

from fastapi.testclient import TestClient

CHEN = "clinician-chen"
TIERS = ("High", "Moderate", "Low", "Insufficient history")


def _login(client: TestClient, persona: str) -> dict:
    response = client.post("/sessions", json={"persona": persona})
    assert response.status_code in (200, 201), response.text
    tok = response.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def _case(client: TestClient, patient_id: str, persona: str = CHEN) -> dict:
    headers = _login(client, persona)
    response = client.get(f"/clinician/patients/{patient_id}/case", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _items(case: dict) -> list[dict]:
    items = list(case["topEvidence"]) + list(case["evidenceFor"]) + list(case["evidenceAgainst"])
    for label in case["conflictingLabels"]:
        items.extend(label["sources"])
    return items


def _text(value: object) -> str:
    return json.dumps(value).lower()


def _asas(case: dict) -> list[dict]:
    return [c for c in case["criteria"] if "asas" in (c["criterionKey"] + " " + c["label"]).lower()]


def test_tc024_loaded_records_are_used_as_evidence_in_the_case(client: TestClient) -> None:
    case = _case(client, "synth-hero-01")
    items = _items(case)
    assert items
    for item in items:
        assert item["source"]
    crp = [i for i in items if "c-reactive" in _text(i) or "crp" in _text(i)]
    uveitis = [i for i in items if "uveitis" in _text(i)]
    assert crp or uveitis
    for item in crp + uveitis:
        assert item["date"]
        assert item["timelineItemId"]


def test_tc027_unused_resource_is_not_shown_as_evidence_in_the_case(client: TestClient) -> None:
    case = _case(client, "synth-hero-02")
    assert "splint" not in _text(
        [case["topEvidence"], case["evidenceFor"], case["evidenceAgainst"]]
    )
    assert "splint" not in _text(case["conflictingLabels"])
    assert "splint" not in _text(case["criteria"])


def test_tc033_iliac_side_only_mri_findings_are_structured_evidence(client: TestClient) -> None:
    case = _case(client, "synth-hero-03", "clinician-patel")
    tl = "tl-synth-hero-03-mri-2024-02-12"
    mri = [i for i in _items(case) if i["timelineItemId"] == tl]
    texts = [_text(i) for i in mri]
    assert any("sclerosis" in t and "iliac" in t for t in texts)
    assert any("edema" in t and "iliac" in t for t in texts)
    assert any("erosion" in t for t in texts)
    for item in mri:
        assert (item["date"] or "").startswith("2024-02-12")
        assert item["source"]
    joined = " ".join(texts)
    assert "erosions present" not in joined
    assert "sacral side affected" not in joined
    assert not any(str(i["label"]).lower().startswith("sacral") for i in mri)


def test_tc094_asas_style_criterion_met_and_cites_its_data(client: TestClient) -> None:
    case = _case(client, "synth-rule-01")
    asas = _asas(case)
    assert asas
    assert any(c["met"] is True for c in asas)
    met = [c for c in asas if c["met"]][0]
    assert len(met["cited"]) >= 2
    cited = _text(met["cited"])
    assert "hla" in cited
    assert "2024-02-12" in cited or "inflammatory" in cited


def test_tc096_back_pain_shorter_than_three_months_does_not_meet_asas(client: TestClient) -> None:
    case = _case(client, "synth-rule-02")
    asas = _asas(case)
    assert asas
    assert all(c["met"] is False for c in asas)


def test_tc097_back_pain_after_age_45_does_not_meet_asas(client: TestClient) -> None:
    case = _case(client, "synth-rule-04")
    asas = _asas(case)
    assert asas
    assert all(c["met"] is False for c in asas)


def test_tc101_spartan_points_total_with_threshold_of_3(client: TestClient) -> None:
    case = _case(client, "synth-rule-01")
    assert isinstance(case["spartanPoints"], int)
    assert case["spartanThreshold"] == 3
    spartan = [c for c in case["criteria"] if "spartan" in (c["criterionKey"] + c["label"]).lower()]
    assert case["spartanPoints"] == sum(c["points"] or 0 for c in spartan)


def test_tc103_spartan_points_for_a_patient_aged_exactly_45(client: TestClient) -> None:
    case = _case(client, "synth-rule-05")
    assert isinstance(case["spartanPoints"], int)
    assert case["spartanThreshold"] == 3


def test_tc105_two_engine_runs_on_same_data_give_identical_results(client: TestClient) -> None:
    first = _case(client, "synth-rule-01")
    second = _case(client, "synth-rule-06")
    assert first["tierBlock"]["tier"] == second["tierBlock"]["tier"]
    assert first["spartanPoints"] == second["spartanPoints"]

    def view(case: dict) -> list[tuple]:
        return sorted((c["criterionKey"], c["met"], c["points"]) for c in case["criteria"])

    assert view(first) == view(second)


def test_tc080_hannah_shows_rules_firing_tier_below_high_and_alternative(
    client: TestClient,
) -> None:
    case = _case(client, "synth-hero-03", "clinician-patel")
    assert any(c["met"] for c in _asas(case))
    assert case["tierBlock"]["tier"] in ("Moderate", "Low")
    assert "pattern consistent with osteitis condensans ilii" in (case["alternative"] or "").lower()


def test_tc082_dana_is_moderate_at_most_with_counter_evidence(client: TestClient) -> None:
    case = _case(client, "synth-hero-06", "clinician-patel")
    assert case["tierBlock"]["tier"] in ("Moderate", "Low")
    against = _text(case["evidenceAgainst"])
    assert "c-reactive" in against or "crp" in against or "esr" in against
    assert "nsaid" in against or "naproxen" in against or "ibuprofen" in against


def test_tc087_uveitis_is_cited_among_top_evidence_for_maya(client: TestClient) -> None:
    case = _case(client, "synth-hero-04")
    top = case["topEvidence"]
    assert any("uveitis" in _text(i) for i in top)
    assert "chiropract" not in _text([i for i in top if "uveitis" not in _text(i)] or [])


def test_tc091_patient_reported_stiffness_carries_its_own_source_label(
    client: TestClient,
) -> None:
    case = _case(client, "synth-hero-04")
    items = _items(case)
    stiff = [i for i in items if "stiff" in _text(i) and (i["date"] or "").startswith("2023-02-20")]
    assert stiff
    assert "patient" in stiff[0]["source"].lower()
    others = {i["source"] for i in items if "stiff" not in _text(i)}
    assert stiff[0]["source"] not in others


def test_tc133_clinician_reads_the_full_one_page_case_for_marcus(client: TestClient) -> None:
    case = _case(client, "synth-hero-01")
    assert case["tierBlock"]["tier"] == "High"
    assert case["tierBlock"]["reason"]
    assert len(case["topEvidence"]) == 5
    assert isinstance(case["evidenceFor"], list) and case["evidenceFor"]
    assert isinstance(case["evidenceAgainst"], list)
    assert isinstance(case["conflictingLabels"], list)
    assert case["criteria"]
    assert case["suggestedWorkup"]
    assert case["disclaimer"]


def test_tc140_tier_and_one_line_reason_come_together_in_the_top_block(
    client: TestClient,
) -> None:
    case = _case(client, "synth-hero-01")
    block = case["tierBlock"]
    assert block["tier"] == "High"
    assert block["reason"].strip()
    assert "\n" not in block["reason"].strip()


def test_tc112_clinician_opens_the_summary_of_a_patient_chosen_from_the_list(
    client: TestClient,
) -> None:
    headers = _login(client, CHEN)
    listing = client.get("/patients/risk", headers=headers)
    assert listing.status_code == 200, listing.text
    row = {p["synthHeroId"]: p for p in listing.json()["patients"]}["synth-hero-01"]
    response = client.get("/clinician/patients/synth-hero-01/case", headers=headers)
    assert response.status_code == 200, response.text
    case = response.json()
    assert case["patientId"] == "synth-hero-01"
    assert case["patientName"] == row["name"]
    assert case["tierBlock"]["tier"] == row["tier"] == "High"
