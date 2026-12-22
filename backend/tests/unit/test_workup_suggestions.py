import re

from app.assessment.workup import build_workup
from app.schemas import EvidenceItemRead

BANNED = re.compile(r"biologic|adalimumab|etanercept|\border\b|schedule|book|bill|prescri", re.I)


def ev(label, detail):
    return EvidenceItemRead(label=label, detail=detail, source="Clinic")


MARCUS = [
    ev("Back pain", "Inflammatory back pain, young onset"),
    ev("HLA-B27", "HLA-B27 positive"),
    ev("Uveitis", "Uveitis episode"),
]
HANNAH = [
    ev("MRI", "MRI: sclerosis and bone marrow edema, iliac side only"),
    ev("HLA-B27", "HLA-B27 positive"),
]


def test_ac052_each_item_has_a_reason_tied_to_evidence():
    items = build_workup(MARCUS, "High")
    assert items
    for i in items:
        assert i.reason and i.evidence


def test_ac053_wording_is_a_suggestion_without_actions():
    for case in (MARCUS, HANNAH):
        for i in build_workup(case, "High"):
            assert i.text.startswith("Consider")
            assert not BANNED.search(f"{i.text} {i.reason}")
            assert "has axSpA" not in i.text


def test_ac054_hannah_gets_imaging_review_and_no_biologics():
    texts = " ".join(i.text for i in build_workup(HANNAH, "Moderate"))
    assert "rheumatology review of the imaging" in texts
    assert "unchanged" in texts
    assert not BANNED.search(texts)
