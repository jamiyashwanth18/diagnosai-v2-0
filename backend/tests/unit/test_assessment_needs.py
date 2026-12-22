from app.assessment.needs import INSUFFICIENT, what_we_need


def test_ac033_insufficient_history_lists_intake_and_older_records():
    items = " ".join(what_we_need(INSUFFICIENT)).lower()
    assert "intake" in items
    assert "older records" in items


def test_ac034_insufficient_history_is_a_different_label_from_low():
    assert INSUFFICIENT != "Low"
    assert what_we_need("Low") == []
