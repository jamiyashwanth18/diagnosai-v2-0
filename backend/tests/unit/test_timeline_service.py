from datetime import UTC, date, datetime

from sqlalchemy.orm import Session

from app.models import ClaimLine, LoadRun, Patient, TimelineItem
from app.timeline.service import build_timeline


def _seed(db: Session) -> Patient:
    patient = Patient(
        id="pt1", persona_id="synth-x", is_synthetic=True, loaded_at=datetime.now(UTC)
    )
    db.add(patient)
    db.add(
        LoadRun(
            id="lr1", persona_id="synth-x", status="loaded", messages=[], ran_at=datetime.now(UTC)
        )
    )
    db.flush()
    db.add(
        ClaimLine(
            id="cl1",
            patient_id="pt1",
            load_run_id="lr1",
            row_number=1,
            source_file="c.csv",
            service_date=date(2023, 4, 3),
            provider="Pharm",
            diagnosis_code="M54.5",
            claim_type="pharmacy fill",
        )
    )
    db.flush()
    db.add_all(
        [
            TimelineItem(
                id="a",
                patient_id="pt1",
                source_tag="record",
                item_date=date(2023, 3, 14),
                description="Visit",
                provider="Clinic",
            ),
            TimelineItem(
                id="b",
                patient_id="pt1",
                source_tag="claim",
                claim_line_id="cl1",
                item_date=date(2023, 4, 3),
                description="Claim",
                provider="Pharm",
            ),
            TimelineItem(
                id="c",
                patient_id="pt1",
                source_tag="record",
                item_date=date(2023, 5, 2),
                description="MRI",
            ),
        ]
    )
    db.flush()
    return patient


def test_ac016_merges_records_and_claims_newest_first(db_session: Session):
    patient = _seed(db_session)
    result = build_timeline(db_session, patient, "desc", None)
    assert [i.id for i in result.items] == ["c", "b", "a"]
    assert result.order == "desc"


def test_ac022_ac023_answer_has_no_tier_score_or_condition_fields(db_session: Session):
    patient = _seed(db_session)
    result = build_timeline(db_session, patient, "asc", None)
    banned = {"tier", "risk", "score", "condition", "disease", "axspa"}
    keys = set(result.model_dump()) | {k for i in result.items for k in i.model_dump()}
    assert not {k for k in keys if any(b in k.lower() for b in banned)}
    assert len({tuple(i.model_dump()) for i in result.items}) == 1


def test_ac016_oldest_first(db_session: Session):
    patient = _seed(db_session)
    result = build_timeline(db_session, patient, "asc", None)
    assert [i.id for i in result.items] == ["a", "b", "c"]


def test_ac017_items_carry_date_description_and_optional_provider(db_session: Session):
    patient = _seed(db_session)
    items = {i.id: i for i in build_timeline(db_session, patient, "asc", "b").items}
    assert items["a"].provider == "Clinic" and items["a"].description == "Visit"
    assert items["c"].provider is None and items["c"].item_date == date(2023, 5, 2)
    assert items["b"].diagnosis_code == "M54.5" and items["b"].focused
    assert not items["a"].focused
