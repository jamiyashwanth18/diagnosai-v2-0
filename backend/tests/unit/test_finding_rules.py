from app.extraction.rules import match_text

REPORT = "Sclerosis and edema on the iliac side only with no erosions. Findings of sacroiliitis."


def _by_code(text):
    return {(m.code, m.negated): m for m in match_text(text)}


def test_ac014_picks_up_iliac_only_findings_and_no_erosions():
    found = _by_code(REPORT)
    assert found[("sclerosis", False)].laterality == "iliac_only"
    assert found[("edema", False)].laterality == "iliac_only"
    assert ("erosions", True) in found
    assert ("erosions", False) not in found
    assert ("sacroiliitis", False) in found


def test_ac015_rules_need_no_outside_service():
    assert match_text("Bilateral sacroiliitis.")[0].code == "sacroiliitis"
