from datetime import date

from app.assessment.rules import score
from app.rules.pack import Evidence, Facts


def _facts(first: date, last: date) -> Facts:
    return Facts(
        date(1980, 1, 1),
        (
            Evidence("condition", "fhir_resource:a", None, "Check-up", first),
            Evidence("condition", "fhir_resource:b", None, "Check-up", last),
        ),
    )


def test_ac032_ten_months_of_records_is_insufficient_history_not_low():
    tier, _ = score(_facts(date(2024, 1, 1), date(2024, 11, 1)), 0)
    assert tier == "Insufficient history"
    assert tier != "Low"


def test_ac032_a_full_year_of_records_can_be_low():
    tier, _ = score(_facts(date(2023, 1, 1), date(2024, 11, 1)), 0)
    assert tier == "Low"
