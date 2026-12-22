from sqlalchemy.orm import Session

from app.timeline.service import build_timeline
from tests.unit.test_timeline_service import _seed


def test_ac019_ac020_items_carry_record_or_insurance_claim(db_session: Session):
    patient = _seed(db_session)
    tags = {i.id: i.source_tag for i in build_timeline(db_session, patient, "asc", None).items}
    assert tags == {"a": "Record", "b": "Insurance claim", "c": "Record"}


def test_ac021_every_item_has_one_tag_in_both_orders(db_session: Session):
    patient = _seed(db_session)
    for order in ("asc", "desc"):
        items = build_timeline(db_session, patient, order, None).items
        assert len(items) == 3
        assert all(i.source_tag in ("Record", "Insurance claim") for i in items)
