from datetime import date

from app.rules.engine import run_engine
from app.rules.pack import Evidence, Facts


def _facts(birth=date(1990, 1, 1), flags=True):
    ev = [
        Evidence("condition", "fhir_resource:a", "M54.5", "Chronic low back pain", date(2020, 1, 1))
    ]
    if flags:
        ev.append(
            Evidence("observation", "fhir_resource:b", None, "HLA-B27 positive", date(2021, 1, 1))
        )
        ev.append(
            Evidence("finding", "extracted_finding:c", None, "Sacroiliitis", date(2021, 2, 1))
        )
    return Facts(birth, tuple(ev))


def test_ac026_asas_met_and_cites_data():
    res = run_engine(_facts())
    asas = res.criteria[0]
    assert asas.met
    sources = {c["source"] for c in asas.cited}
    assert {"fhir_resource:a", "fhir_resource:b", "extracted_finding:c"} <= sources


def test_ac026_not_met_without_a_flag():
    assert not run_engine(_facts(flags=False)).criteria[0].met


def test_ac026_negated_finding_does_not_count():
    f = _facts(flags=False)
    neg = Evidence("finding", "extracted_finding:n", None, "Sacroiliitis", date(2021, 1, 1), True)
    assert not run_engine(Facts(f.birth_date, f.evidence + (neg,))).criteria[0].met


def test_ac027_spartan_points_and_threshold_for_age_45_or_younger():
    res = run_engine(_facts())
    assert res.spartan_points == 3
    assert res.spartan_threshold == 3


def test_ac027_no_spartan_for_older_patient():
    res = run_engine(_facts(birth=date(1950, 1, 1)))
    assert res.spartan_points is None


def test_ac028_same_data_same_result():
    assert run_engine(_facts()) == run_engine(_facts())
