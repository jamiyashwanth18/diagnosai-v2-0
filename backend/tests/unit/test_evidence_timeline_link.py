from sqlalchemy.orm import Session

from app.assessment.case_summary import _item
from app.timeline.service import build_timeline
from tests.unit.test_timeline_service import _seed


def test_ac025_evidence_item_shares_date_and_tag_with_its_timeline_entry(db_session: Session):
    patient = _seed(db_session)
    item = _item(db_session, "claim_line:cl1", "Claim", "", None)
    entry = next(
        i
        for i in build_timeline(db_session, patient, "asc", item.timeline_item_id).items
        if i.focused
    )
    assert item.timeline_item_id == "b"
    assert item.date == entry.item_date.isoformat()
    assert item.source == entry.source_tag == "Insurance claim"
