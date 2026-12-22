import copy

import pytest

from app.fhir.validation import FhirValidationError, validate_bundle

BUNDLE = {
    "resourceType": "Bundle",
    "type": "collection",
    "entry": [
        {"resource": {"resourceType": "Patient", "id": "p1", "gender": "female"}},
        {
            "resource": {
                "resourceType": "Condition",
                "id": "c1",
                "subject": {"reference": "Patient/p1"},
            }
        },
    ],
}


def test_ac010_accepts_a_valid_bundle():
    assert len(validate_bundle(BUNDLE)) == 2


@pytest.mark.parametrize("bad", [None, [], {"resourceType": "Patient"}])
def test_ac010_rejects_a_non_bundle(bad):
    with pytest.raises(FhirValidationError):
        validate_bundle(bad)


def test_ac010_names_a_missing_required_field():
    bundle = copy.deepcopy(BUNDLE)
    del bundle["entry"][1]["resource"]["subject"]
    with pytest.raises(FhirValidationError, match="Condition/c1 is missing required field"):
        validate_bundle(bundle)


def test_ac010_names_a_dangling_reference():
    bundle = copy.deepcopy(BUNDLE)
    bundle["entry"][1]["resource"]["subject"]["reference"] = "Patient/zzz"
    with pytest.raises(FhirValidationError, match="does not resolve"):
        validate_bundle(bundle)


def test_ac010_rejects_a_bundle_without_patient():
    bundle = copy.deepcopy(BUNDLE)
    bundle["entry"] = bundle["entry"][:0] + [{"resource": {"resourceType": "Basic", "id": "b1"}}]
    with pytest.raises(FhirValidationError, match="exactly one Patient"):
        validate_bundle(bundle)


def test_ac009_accepts_an_unused_resource_type():
    bundle = copy.deepcopy(BUNDLE)
    bundle["entry"].append({"resource": {"resourceType": "Coverage", "id": "x1"}})
    assert len(validate_bundle(bundle)) == 3
