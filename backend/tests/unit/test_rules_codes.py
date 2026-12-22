from app.rules.codes import load_codes, matches


def test_ac026_every_code_list_is_labelled_pending_review():
    data = load_codes("axspa")
    assert data["code_lists"]
    for code_list in data["code_lists"].values():
        assert code_list["review_status"] == "pending clinical review"


def test_ac026_matches_by_code_or_text():
    lst = load_codes("axspa")["code_lists"]["hla_b27_loinc"]
    assert matches(lst, "46295-6", None)
    assert matches(lst, None, "HLA-B27 positive")
    assert not matches(lst, "X", "other")
