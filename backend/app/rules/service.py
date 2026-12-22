"""Runs the rule engine on a patient's stored data and saves the assessment."""

from uuid import uuid4

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import (
    Assessment,
    ClaimLine,
    CriterionResult,
    ExtractedFinding,
    FhirResource,
    Patient,
)
from app.rules.engine import run_engine
from app.rules.pack import Evidence, Facts


def _coding(raw: dict) -> tuple[str | None, str]:
    code = raw.get("code") or {}
    codings = code.get("coding") or [{}]
    text = " ".join(str(x) for x in [code.get("text"), codings[0].get("display")] if x)
    return codings[0].get("code"), text


def build_facts(db: Session, patient: Patient) -> Facts:
    evidence: list[Evidence] = []
    resources = db.scalars(
        select(FhirResource)
        .where(
            FhirResource.patient_id == patient.id,
            FhirResource.resource_type.in_(["Condition", "Observation"]),
        )
        .order_by(FhirResource.id)
    ).all()
    when_by_resource = {}
    for r in resources:
        code, text = _coding(r.raw)
        when_by_resource[r.id] = r.effective_date
        evidence.append(
            Evidence(r.resource_type.lower(), f"fhir_resource:{r.id}", code, text, r.effective_date)
        )
    findings = db.scalars(
        select(ExtractedFinding)
        .where(ExtractedFinding.patient_id == patient.id)
        .order_by(ExtractedFinding.id)
    ).all()
    for f in findings:
        report = db.get(FhirResource, f.fhir_resource_id)
        evidence.append(
            Evidence(
                "finding",
                f"extracted_finding:{f.id}",
                None,
                f"{f.label}: {f.snippet}",
                report.effective_date if report else None,
                f.negated,
            )
        )
    claims = db.scalars(
        select(ClaimLine).where(ClaimLine.patient_id == patient.id).order_by(ClaimLine.id)
    ).all()
    for c in claims:
        evidence.append(
            Evidence("claim", f"claim_line:{c.id}", c.diagnosis_code, "", c.service_date)
        )
    return Facts(patient.birth_date, tuple(evidence))


def assess_patient(db: Session, patient_id: str) -> Assessment:
    """Run the engine and replace the patient's stored assessment with the result."""
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise LookupError(patient_id)
    result = run_engine(build_facts(db, patient))
    old = db.scalars(select(Assessment.id).where(Assessment.patient_id == patient_id)).all()
    if old:
        db.execute(delete(CriterionResult).where(CriterionResult.assessment_id.in_(old)))
        db.execute(delete(Assessment).where(Assessment.id.in_(old)))
    assessment = Assessment(
        id=str(uuid4()),
        patient_id=patient_id,
        pack="axspa",
        tier=result.tier,
        spartan_points=result.spartan_points,
        spartan_threshold=result.spartan_threshold,
    )
    db.add(assessment)
    db.flush()
    for c in result.criteria:
        db.add(
            CriterionResult(
                id=str(uuid4()),
                assessment_id=assessment.id,
                criterion_key=c.key,
                label=c.label,
                met=c.met,
                points=c.points,
                cited=list(c.cited),
            )
        )
    db.commit()
    return assessment
