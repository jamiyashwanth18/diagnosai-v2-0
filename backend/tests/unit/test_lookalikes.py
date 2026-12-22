from app.engine.lookalikes import cap_tier, detect
from app.rules.pack import Evidence, Facts


def _hannah(**drop):
    items = {
        "pp": Evidence("condition", "fhir_resource:1", None, "Postpartum onset of back pain"),
        "sc": Evidence("finding", "extracted_finding:2", None, "Sclerosis: iliac side only"),
        "ne": Evidence("finding", "extracted_finding:3", None, "Erosions: no erosions", None, True),
        "crp": Evidence("observation", "fhir_resource:4", None, "CRP normal"),
    }
    for k in drop:
        items.pop(k)
    return Facts(None, tuple(items.values()))


def _dana(claims=6):
    ev = [
        Evidence("condition", "fhir_resource:1", None, "Widespread pain"),
        Evidence("condition", "fhir_resource:2", None, "Poor sleep"),
        Evidence("observation", "fhir_resource:3", None, "Labs normal"),
        Evidence("observation", "fhir_resource:4", None, "Poor NSAID response"),
    ]
    ev += [Evidence("claim", f"claim_line:{i}", None, "") for i in range(claims)]
    return Facts(None, tuple(ev))


def test_ac035_detects_osteitis_condensans_with_sources():
    found = detect(_hannah())
    assert found.alternative == "pattern consistent with osteitis condensans ilii"
    assert all(i["source"] for i in found.counter_evidence)


def test_ac035_no_pattern_when_a_part_is_missing():
    assert detect(_hannah(pp=1)) is None


def test_ac036_detects_fibromyalgia_with_labs_and_nsaid_evidence():
    found = detect(_dana())
    labels = [i["label"] for i in found.counter_evidence]
    assert "Normal labs" in labels and "Poor NSAID response" in labels
    assert found.max_tier == "medium"


def test_ac036_few_visits_is_not_the_pattern():
    assert detect(_dana(claims=2)) is None


def test_ac037_every_item_has_a_source_link():
    assert all(i["source"] for i in detect(_dana()).counter_evidence)


def test_ac035_cap_tier_only_lowers():
    assert cap_tier("high", "medium") == "medium"
    assert cap_tier("low", "medium") == "low"
