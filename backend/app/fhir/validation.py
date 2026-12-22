"""Checks that a bundle is valid FHIR R4: shape, resourceType, required fields, references."""

from typing import Any

BUNDLE_TYPES = {
    "document",
    "message",
    "transaction",
    "transaction-response",
    "batch",
    "batch-response",
    "history",
    "searchset",
    "collection",
}

# Required fields per resource type (FHIR R4 cardinality 1..1 on the fields we read).
REQUIRED_FIELDS: dict[str, tuple[str, ...]] = {
    "Encounter": ("status", "class"),
    "Condition": ("subject",),
    "Observation": ("status", "code"),
    "MedicationRequest": ("status", "intent", "subject"),
    "Procedure": ("status", "subject"),
    "DiagnosticReport": ("status", "code"),
}

# Patient fields that hold real-world identifiers (MRN, phone, email, address, photo).
REAL_IDENTIFIER_FIELDS = ("identifier", "telecom", "address", "photo")

# Fields that point at the patient.
PATIENT_REFERENCE_FIELDS = ("subject", "patient")


class FhirValidationError(ValueError):
    """A bundle that is not valid FHIR R4. `problems` names each problem found."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__("; ".join(problems))


def _reference_targets(entry: dict[str, Any], resource: dict[str, Any]) -> set[str]:
    targets = {f"{resource['resourceType']}/{resource['id']}"}
    full_url = entry.get("fullUrl")
    if isinstance(full_url, str):
        targets.add(full_url)
    return targets


def validate_bundle(bundle: Any) -> list[dict[str, Any]]:
    """Return the bundle's resources, or raise FhirValidationError naming every problem."""
    if not isinstance(bundle, dict):
        raise FhirValidationError(["The bundle must be a JSON object."])
    if bundle.get("resourceType") != "Bundle":
        raise FhirValidationError(
            [f"resourceType must be 'Bundle', found {bundle.get('resourceType')!r}."]
        )
    problems: list[str] = []
    if bundle.get("type") not in BUNDLE_TYPES:
        problems.append(f"Bundle.type {bundle.get('type')!r} is missing or not a FHIR R4 type.")
    entries = bundle.get("entry")
    if not isinstance(entries, list) or not entries:
        problems.append("Bundle.entry must be a non-empty list.")
        raise FhirValidationError(problems)

    resources: list[dict[str, Any]] = []
    targets: set[str] = set()
    for index, entry in enumerate(entries):
        resource = entry.get("resource") if isinstance(entry, dict) else None
        if not isinstance(resource, dict):
            problems.append(f"Bundle.entry[{index}] has no resource object.")
            continue
        rtype = resource.get("resourceType")
        if not isinstance(rtype, str) or not rtype:
            problems.append(f"Bundle.entry[{index}].resource has no resourceType.")
            continue
        rid = resource.get("id")
        if not isinstance(rid, str) or not rid:
            problems.append(f"Bundle.entry[{index}] ({rtype}) has no id.")
            continue
        for field in REQUIRED_FIELDS.get(rtype, ()):
            if resource.get(field) in (None, "", [], {}):
                problems.append(f"{rtype}/{rid} is missing required field '{field}'.")
        resources.append(resource)
        targets |= _reference_targets(entry, resource)

    patients = [r for r in resources if r["resourceType"] == "Patient"]
    if len(patients) != 1:
        problems.append(f"The bundle must hold exactly one Patient, found {len(patients)}.")

    for resource in resources:
        for field in PATIENT_REFERENCE_FIELDS:
            ref = resource.get(field)
            if isinstance(ref, dict) and resource["resourceType"] != "Patient":
                target = ref.get("reference")
                if not isinstance(target, str) or target not in targets:
                    problems.append(
                        f"{resource['resourceType']}/{resource['id']}.{field}.reference "
                        f"{target!r} does not resolve to a resource in the bundle."
                    )
    for patient in patients:
        for field in REAL_IDENTIFIER_FIELDS:
            if patient.get(field):
                problems.append(
                    f"Patient/{patient['id']} carries '{field}': real identifiers are "
                    "not allowed, the product holds synthetic data only."
                )
    if problems:
        raise FhirValidationError(problems)
    return resources
