from datetime import date

from app.assessment.criteria import MET, MISSING, NOT_MET, criterion_status
from app.rules.pack import Evidence, Facts

PAIN = Evidence("condition", "fhir_resource:a", "M54.5", "Low back pain", date(2024, 5, 20))
NEG_HLA = Evidence(
    "observation", "fhir_resource:b", "46295-6", "HLA-B27 negative", date(2023, 6, 5)
)


def test_ac050_met_stays_met():
    assert criterion_status("hla_b27_positive", True, Facts(None, (PAIN,))) == MET


def test_ac050_a_negative_result_is_not_met():
    assert criterion_status("spartan_hla_b27", False, Facts(None, (NEG_HLA,))) == NOT_MET


def test_ac050_short_pain_is_not_met():
    assert criterion_status("spartan_chronic_back_pain", False, Facts(None, (PAIN,))) == NOT_MET


def test_ac051_absent_hla_is_missing_data():
    assert criterion_status("spartan_hla_b27", False, Facts(None, (PAIN,))) == MISSING


def test_ac051_no_imaging_is_missing_data():
    assert criterion_status("spartan_sacroiliitis", False, Facts(None, (PAIN,))) == MISSING
