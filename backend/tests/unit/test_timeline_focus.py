import pytest
from sqlalchemy.orm import Session

from app.timeline.service import build_timeline
from tests.unit.test_timeline_service import _seed


def test_ac024_unknown_focus_is_not_found(db_session: Session):
    patient = _seed(db_session)
    with pytest.raises(LookupError):
        build_timeline(db_session, patient, "desc", "item-not-real")


def test_ac025_focused_entry_keeps_its_date_and_source_tag(db_session: Session):
    patient = _seed(db_session)
    items = {i.id: i for i in build_timeline(db_session, patient, "asc", "b").items}
    assert items["b"].focused and items["b"].source_tag == "Insurance claim"
    assert items["b"].item_date.isoformat() == "2023-04-03"
    assert items["a"].source_tag == "Record"
