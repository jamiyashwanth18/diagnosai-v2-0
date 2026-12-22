from app.assessment.case_summary import build_case_summary
from app.assessment.rules import conflicting_label_for, summary_notes
from app.rules.pack import Evidence


def test_ac047_label_text_and_claim_code_are_recognised():
    assert conflicting_label_for("Fibromyalgia", None)[0] == "Fibromyalgia"
    assert conflicting_label_for("", "F41.9")[0] == "Anxiety"
    assert conflicting_label_for("Chronic back pain", "M54.5") is None


def test_ac048_fibromyalgia_explanation_names_heel_pain_and_nsaid():
    _, why = conflicting_label_for("Fibromyalgia", None)
    assert "heel pain" in why and "NSAID" in why


def test_ac049_negative_hla_and_normal_crp_give_the_note():
    ev = (
        Evidence("observation", "a", None, "HLA-B27 negative"),
        Evidence("observation", "b", None, "CRP normal"),
    )
    assert "axSpA" in summary_notes(ev)[0]
    assert summary_notes(ev[:1]) == []


def test_ac047_priya_lists_both_labels_with_date_and_source(db_session):
    case = build_case_summary(db_session, "synth-hero-02")
    by = {c.label: c for c in case.conflicting_labels}
    assert set(by) == {"Fibromyalgia", "Anxiety"}
    assert by["Fibromyalgia"].date == "2022-10-21"
    assert "Eastside Family Practice" in by["Fibromyalgia"].source
    assert by["Anxiety"].date == "2023-02-04"
    assert by["Anxiety"].source == "Insurance claim"
    assert "heel pain" in by["Fibromyalgia"].explanation
    assert any("do not rule out axSpA" in n for n in case.summary_notes)
