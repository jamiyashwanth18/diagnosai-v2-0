import re

from app.assessment.case_summary import DISCLAIMER, _tier_and_reason
from app.assessment.rules import LABS_NOTE
from app.assessment.workup import build_workup
from app.schemas import EvidenceItemRead

TREATMENT = re.compile(
    r"treatment|therapy|biologic|nsaid|naproxen|start|stop|medicat|dose|prescri", re.I
)
DIAGNOSIS = re.compile(r"(has|have|diagnosed with|diagnosis of) (ax)?spa\b", re.I)


class Crit:
    def __init__(self, label, met):
        self.label, self.met = label, met


def ev(label, detail):
    return EvidenceItemRead(label=label, detail=detail, source="Clinic")


ITEMS = [
    ev("Back pain", "Inflammatory back pain"),
    ev("HLA-B27", "HLA-B27 positive"),
    ev("MRI", "MRI sacroiliac sclerosis"),
    ev("Uveitis", "Uveitis episode"),
]


def test_ac064_reason_says_consider_and_never_states_a_diagnosis():
    _, reason = _tier_and_reason("High", [Crit("HLA-B27 positive", True)], None)
    assert reason.startswith("Consider axSpA")
    assert not DIAGNOSIS.search(reason)


def test_ac064_workup_and_fixed_texts_state_no_diagnosis():
    for i in build_workup(ITEMS, "High"):
        assert i.text.startswith("Consider")
        assert not DIAGNOSIS.search(f"{i.text} {i.reason}")
    assert not DIAGNOSIS.search(f"{DISCLAIMER} {LABS_NOTE}")
    assert "does not diagnose" in DISCLAIMER


def test_ac065_high_tier_workup_and_reason_recommend_no_treatment():
    _, reason = _tier_and_reason("High", [Crit("Uveitis", True)], None)
    assert not TREATMENT.search(reason)
    for i in build_workup(ITEMS, "High"):
        assert not TREATMENT.search(f"{i.text} {i.reason}")
