"""Source labels shown next to an evidence item."""

from app.rules.pack import Evidence

PATIENT_REPORTED = "Patient-reported"
PATIENT_REPORTED_MARK = "patient-reported"


def source_label(e: Evidence) -> str:
    if e.source.startswith("claim_line:"):
        return "Claims"
    if e.source.startswith("extracted_finding:"):
        return "Report text"
    if PATIENT_REPORTED_MARK in e.text.lower():
        return PATIENT_REPORTED
    return "FHIR record"
