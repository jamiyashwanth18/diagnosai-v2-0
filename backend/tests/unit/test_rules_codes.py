import json

import pytest

from app.routers.clinician import get_axspa_code_lists
from app.rules import codes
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


def test_ac061_endpoint_labels_every_list():
    res = get_axspa_code_lists(None)
    systems = {item.system for item in res.code_lists}
    assert systems == {"ICD-10", "LOINC"}
    assert res.version
    assert all(i.review_status == "pending clinical review" for i in res.code_lists)
    icd = next(i for i in res.code_lists if i.key == "axspa_diagnosis_icd10")
    assert {"M45", "M46.1", "H20.0"} <= set(icd.codes)


def test_ac062_a_saved_change_is_read_without_logic_edit(tmp_path, monkeypatch):
    data = load_codes("axspa")
    data["code_lists"]["axspa_diagnosis_icd10"]["codes"].append("L40.5")
    (tmp_path / "axspa_codes.json").write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(codes, "CODES_DIR", tmp_path)
    res = get_axspa_code_lists(None)
    icd = next(i for i in res.code_lists if i.key == "axspa_diagnosis_icd10")
    assert "L40.5" in icd.codes


def test_ac061_an_unlabelled_list_is_refused(tmp_path, monkeypatch):
    data = load_codes("axspa")
    data["code_lists"]["crp_loinc"]["review_status"] = "validated"
    (tmp_path / "axspa_codes.json").write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(codes, "CODES_DIR", tmp_path)
    with pytest.raises(ValueError):
        load_codes("axspa")
