"""Processing step: store rule matches of a report as extracted findings."""

import base64
import binascii
from uuid import uuid4

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.extraction.rules import match_text
from app.models import ExtractedFinding, FhirResource

_TEXT_KEYS = {"conclusion", "div", "text", "valueString", "description", "title"}


def _collect(node, out: list[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if isinstance(value, str):
                if key in _TEXT_KEYS:
                    out.append(value)
                elif key == "data":
                    try:
                        out.append(base64.b64decode(value, validate=True).decode("utf-8"))
                    except (binascii.Error, UnicodeDecodeError):
                        pass
            else:
                _collect(value, out)
    elif isinstance(node, list):
        for item in node:
            _collect(item, out)


def report_text(resource: FhirResource) -> str:
    parts: list[str] = []
    _collect(resource.raw, parts)
    return "\n".join(parts)


def process_report(db: Session, fhir_resource_id: str) -> list[ExtractedFinding]:
    """Replace the findings of one report with the rule matches of its text."""
    resource = db.scalar(select(FhirResource).where(FhirResource.id == fhir_resource_id))
    if resource is None:
        raise LookupError(f"fhir_resource {fhir_resource_id} not found")
    db.execute(delete(ExtractedFinding).where(ExtractedFinding.fhir_resource_id == resource.id))
    rows = [
        ExtractedFinding(
            id=str(uuid4()),
            fhir_resource_id=resource.id,
            patient_id=resource.patient_id,
            code=m.code,
            label=m.label,
            negated=m.negated,
            laterality=m.laterality,
            snippet=m.snippet,
            method="rules",
        )
        for m in match_text(report_text(resource))
    ]
    db.add_all(rows)
    db.flush()
    return rows
