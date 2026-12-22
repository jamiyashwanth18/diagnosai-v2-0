from app.evidence.service import split_case_evidence
from app.schemas import EvidenceItemRead


def _ev(label: str) -> EvidenceItemRead:
    return EvidenceItemRead(label=label, source="record")


def test_ac045_both_sides_are_kept_apart():
    ev_for, against, none = split_case_evidence([_ev("HLA-B27 positive")], [_ev("Normal CRP")])
    assert [i.label for i in ev_for] == ["HLA-B27 positive"]
    assert [i.label for i in against] == ["Normal CRP"]
    assert none is False


def test_ac045_repeated_items_are_listed_once():
    ev_for, _, _ = split_case_evidence([_ev("a"), _ev("a")], [_ev("b")])
    assert len(ev_for) == 1


def test_ac046_no_evidence_against_is_flagged():
    _, against, none = split_case_evidence([_ev("HLA-B27 positive")], [])
    assert against == []
    assert none is True
