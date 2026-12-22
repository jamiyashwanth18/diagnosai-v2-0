"""Builds the one-page case summary from a patient's latest assessments (decision support only)."""

from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.assessment.criteria import criterion_status
from app.assessment.needs import INSUFFICIENT, what_we_need
from app.assessment.rules import conflicting_label_for, summary_notes
from app.assessment.service import PACK, assess_risk_tier
from app.assessment.workup import build_workup
from app.engine.assessment import assess_with_counter_evidence
from app.evidence.rules import top_evidence
from app.evidence.service import split_case_evidence
from app.evidence.sources import PATIENT_REPORTED_MARK, source_label
from app.models import (
    Assessment,
    ClaimLine,
    CriterionResult,
    DemoPersona,
    ExtractedFinding,
    FhirResource,
    Patient,
    TimelineItem,
)
from app.personas.loader import load_personas
from app.rules.pack import Evidence
from app.rules.service import _coding, build_facts
from app.schemas import (
    CaseSummaryResponse,
    CaseTierBlock,
    ConflictingLabelRead,
    CriterionResultRead,
    EvidenceItemRead,
    WorkupSuggestionRead,
)
from app.seed import seed_claims, seed_personas
from app.timeline.service import timeline_source_tag

TOP_COUNT = 5
TOP_WINDOW_DAYS = 270  # top evidence is the recent evidence: within this span of the newest item
DISCLAIMER = (
    "Decision support only. This summary does not diagnose and does not replace clinical judgement."
)
AXSPA_PACK = "axspa"


def _timeline_id(db: Session, source: str) -> str | None:
    kind, _, key = source.partition(":")
    if kind == "extracted_finding":
        finding = db.get(ExtractedFinding, key)
        if finding is None:
            return None
        key, kind = finding.fhir_resource_id, "fhir_resource"
    column = {
        "fhir_resource": TimelineItem.fhir_resource_id,
        "claim_line": TimelineItem.claim_line_id,
    }.get(kind)
    if column is None:
        return None
    return db.scalars(
        select(TimelineItem.id).where(column == key).order_by(TimelineItem.id)
    ).first()


def _patient_reported(row: TimelineItem) -> bool:
    return PATIENT_REPORTED_MARK in row.description.lower()


def _item(
    db: Session, source: str, label: str, text: str | None, when: str | None
) -> EvidenceItemRead:
    ev = Evidence("", source, None, text or "")
    timeline_id = _timeline_id(db, source)
    row = db.get(TimelineItem, timeline_id) if timeline_id else None
    if when is None and row:
        when = row.item_date.isoformat()
    return EvidenceItemRead(
        label=label,
        detail=text or None,
        date=when,
        # The tag of the target timeline entry, so both show the same source tag.
        source=source_label(ev) if not row or _patient_reported(row) else timeline_source_tag(row),
        timeline_item_id=timeline_id,
    )


def _from_evidence(db: Session, e: Evidence, label: str | None = None) -> EvidenceItemRead:
    text = e.text or (f"Claim {e.code}" if e.code else "")
    item = _item(
        db, e.source, label or text[:80] or e.kind, text, e.when.isoformat() if e.when else None
    )
    return item


def _from_cited(db: Session, c: dict, label: str | None = None) -> EvidenceItemRead:
    text = c.get("text") or ""
    return _item(
        db,
        c.get("source", ""),
        label or c.get("label") or text[:80] or "Record",
        text,
        c.get("date"),
    )


def _tier_and_reason(tier: str, criteria: list[CriterionResult], alternative: str | None):
    if alternative and tier == "High":
        tier = "Moderate"
    if tier == INSUFFICIENT:
        return tier, "The records cover under 12 months, so no tier can be given yet."
    met = [c.label for c in criteria if c.met]
    if not met:
        return tier, "No strong axial spondyloarthritis signals were found in the records."
    return tier, "Consider axSpA because of: " + "; ".join(met[:3]) + "."


def _find_patient(db: Session, patient_id: str) -> Patient | None:
    return (
        db.get(Patient, patient_id)
        or db.scalars(select(Patient).where(Patient.persona_id == patient_id)).first()
    )


def _lookup_patient(db: Session, patient_id: str) -> Patient | None:
    """Find a patient by id or persona id; load the hero personas first when it is missing."""
    found = _find_patient(db, patient_id)
    if found is None:
        seed_personas(db)
        seed_claims(db)
        load_personas(db)
        db.commit()
        found = _find_patient(db, patient_id)
    return found


def _latest(db: Session, patient_id: str, pack: str) -> Assessment | None:
    return db.scalars(
        select(Assessment).where(Assessment.patient_id == patient_id, Assessment.pack == pack)
    ).first()


def _results(db: Session, assessment: Assessment) -> list[CriterionResult]:
    return list(
        db.scalars(
            select(CriterionResult)
            .where(CriterionResult.assessment_id == assessment.id)
            .order_by(CriterionResult.id)
        ).all()
    )


def _conflicting_labels(db: Session, pid: str) -> list[ConflictingLabelRead]:
    """Each label that may not fit, once: from a clinic record first, else from a claim."""
    found: dict[str, ConflictingLabelRead] = {}
    records = db.scalars(
        select(FhirResource)
        .where(FhirResource.patient_id == pid, FhirResource.resource_type == "Condition")
        .order_by(FhirResource.effective_date, FhirResource.id)
    ).all()
    for r in records:
        hit = conflicting_label_for(_coding(r.raw)[1], None)
        if hit and hit[0] not in found:
            who = (r.raw.get("asserter") or {}).get("display")
            found[hit[0]] = ConflictingLabelRead(
                label=hit[0],
                date=r.effective_date.isoformat() if r.effective_date else None,
                source=f"Clinic record at {who}" if who else "Clinic record",
                explanation=hit[1],
            )
    claims = db.scalars(
        select(ClaimLine)
        .where(ClaimLine.patient_id == pid)
        .order_by(ClaimLine.service_date, ClaimLine.id)
    ).all()
    for c in claims:
        hit = conflicting_label_for("", c.diagnosis_code)
        if hit and hit[0] not in found:
            found[hit[0]] = ConflictingLabelRead(
                label=hit[0],
                date=c.service_date.isoformat(),
                source="Insurance claim",
                explanation=hit[1],
            )
    return sorted(found.values(), key=lambda x: (x.date or "", x.label))


def build_case_summary(db: Session, patient_id: str) -> CaseSummaryResponse:
    """Raises LookupError for an unknown patient. Missing assessments are run first."""
    patient = _lookup_patient(db, patient_id)
    if patient is None:
        raise LookupError(patient_id)
    pid = patient.id
    axspa = _latest(db, pid, AXSPA_PACK) or assess_with_counter_evidence(db, pid)
    risk = _latest(db, pid, PACK) or assess_risk_tier(db, pid)
    risk_rows = _results(db, risk)
    axspa_rows = _results(db, axspa)
    tier, reason = _tier_and_reason(risk.tier, risk_rows, axspa.alternative)

    facts = build_facts(db, patient)
    criteria = []
    for row in risk_rows + axspa_rows:
        cited = [{**c, "timelineItemId": _timeline_id(db, c.get("source", ""))} for c in row.cited]
        criteria.append(
            CriterionResultRead(
                criterion_key=row.criterion_key,
                label=row.label,
                met=row.met,
                status=criterion_status(row.criterion_key, row.met, facts),
                points=row.points,
                cited=cited,
            )
        )

    by_source = {e.source: e for e in facts.evidence}
    against_sources = {c.get("source") for c in (axspa.counter_evidence or [])}
    ordered: list[EvidenceItemRead] = []
    seen: set[str] = set()
    seen_entries: set[str] = set()

    def add(source: str, item: EvidenceItemRead) -> None:
        """Top evidence argues for the case: one item per timeline entry, none from the counter-evidence."""
        entry = item.timeline_item_id
        if source and source not in seen and source not in against_sources and entry:
            if entry in seen_entries:
                return
            seen.add(source)
            seen_entries.add(entry)
            ordered.append(item)

    for t in top_evidence(facts.evidence):
        e = by_source.get(t["source"])
        if e:
            add(t["source"], _from_evidence(db, e, t["label"]))
    for row in risk_rows:
        for c in row.cited if row.met else []:
            add(c.get("source", ""), _from_cited(db, c, row.label))
    live = [e for e in facts.evidence if not e.negated and e.text]
    for e in sorted(
        live, key=lambda e: (e.when is not None, e.when or date.min, e.source), reverse=True
    ):
        add(e.source, _from_evidence(db, e))
    for e in facts.evidence:
        if not e.text:
            add(e.source, _from_evidence(db, e))
    ordered.sort(key=lambda i: i.date or "", reverse=True)  # newest first; stable on ties
    dated = [date.fromisoformat(i.date[:10]) for i in ordered if i.date]
    if dated:
        cutoff = max(dated) - timedelta(days=TOP_WINDOW_DAYS)
        ordered = [i for i in ordered if not i.date or date.fromisoformat(i.date[:10]) >= cutoff]
    top = ordered[:TOP_COUNT]
    for i, item in enumerate(top, start=1):
        item.rank = i

    evidence_for = [
        _from_cited(db, c, row.label)
        for row in risk_rows + axspa_rows
        if row.met
        for c in row.cited
    ]
    evidence_for += [
        _from_evidence(db, e) for e in facts.evidence if e.kind == "finding" and not e.negated
    ]
    evidence_for += [
        _from_evidence(db, e)
        for e in facts.evidence
        if e.kind in ("condition", "observation")
        and e.text
        and not e.negated
        and e.source not in against_sources
    ]
    against = [_from_cited(db, c) for c in (axspa.counter_evidence or [])]
    against += [_from_evidence(db, e) for e in facts.evidence if e.negated]

    evidence_for, against, none_against = split_case_evidence(evidence_for, against)

    conflicting = _conflicting_labels(db, pid)

    workup = build_workup(
        [_from_evidence(db, e) for e in facts.evidence if not e.negated and e.text], tier
    )
    if axspa.alternative:
        workup.append(
            WorkupSuggestionRead(
                text=f"Consider whether the {axspa.alternative} explains the picture.",
                reason="A look-alike pattern was found.",
            )
        )
    if not workup:
        workup.append(
            WorkupSuggestionRead(text="Consider rheumatology review of the history and imaging.")
        )

    persona = db.get(DemoPersona, patient.persona_id)
    return CaseSummaryResponse(
        tier_block=CaseTierBlock(tier=tier, reason=reason),
        patient_id=patient.persona_id,
        patient_name=persona.name if persona else patient.persona_id,
        top_evidence=top,
        evidence_for=evidence_for,
        evidence_against=against,
        no_evidence_against_found=none_against,
        conflicting_labels=conflicting,
        criteria=criteria,
        spartan_points=axspa.spartan_points,
        spartan_threshold=axspa.spartan_threshold,
        alternative=axspa.alternative,
        suggested_workup=workup,
        what_we_need=what_we_need(tier),
        summary_notes=summary_notes(facts.evidence),
        disclaimer=DISCLAIMER,
    )
