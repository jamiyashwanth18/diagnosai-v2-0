from datetime import UTC, date, datetime

from sqlalchemy import select

from app.models import Assessment, ClaimLine, CriterionResult, LoadRun, Patient
from app.rules.service import assess_patient


def _seed(db):
    db.add(
        Patient(
            id="p1",
            persona_id="persona_r",
            birth_date=date(1990, 1, 1),
            is_synthetic=True,
            loaded_at=datetime.now(UTC),
        )
    )
    db.add(
        LoadRun(
            id="lr",
            persona_id="persona_r",
            status="ok",
            messages=[],
            ran_at=datetime.now(UTC),
            source_kind="claims",
            skipped_rows=[],
        )
    )
    db.flush()
    for i, d in enumerate([date(2020, 1, 1), date(2021, 1, 1)]):
        db.add(
            ClaimLine(
                id=f"c{i}",
                patient_id="p1",
                load_run_id="lr",
                row_number=i,
                source_file="x.csv",
                service_date=d,
                diagnosis_code="M54.5",
            )
        )
    db.commit()


def test_ac027_saves_points_and_threshold(db_session):
    _seed(db_session)
    a = assess_patient(db_session, "p1")
    assert a.spartan_threshold == 3
    assert a.spartan_points == 1
    keys = {c.criterion_key for c in db_session.scalars(select(CriterionResult)).all()}
    assert "asas" in keys


def test_ac028_running_twice_gives_identical_results(db_session):
    _seed(db_session)

    def snap():
        a = assess_patient(db_session, "p1")
        rows = db_session.scalars(
            select(CriterionResult).where(CriterionResult.assessment_id == a.id)
        ).all()
        return (
            a.tier,
            a.spartan_points,
            sorted((r.criterion_key, r.met, r.points, str(r.cited)) for r in rows),
        )

    assert snap() == snap()
    assert len(db_session.scalars(select(Assessment)).all()) == 1


def test_ac026_asas_not_met_without_flag(db_session):
    _seed(db_session)
    a = assess_patient(db_session, "p1")
    row = db_session.scalar(
        select(CriterionResult).where(
            CriterionResult.assessment_id == a.id, CriterionResult.criterion_key == "asas"
        )
    )
    assert row.met is False
