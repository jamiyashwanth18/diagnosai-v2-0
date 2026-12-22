import copy

import pytest

from app.fhir.validation import FhirValidationError, validate_bundle

BUNDLE = {
    "resourceType": "Bundle",
    "type": "collection",
    "entry": [{"resource": {"resourceType": "Patient", "id": "p1", "name": [{"given": ["Ann"]}]}}],
}


def test_ac058_accepts_a_patient_without_real_identifiers():
    assert len(validate_bundle(BUNDLE)) == 1


@pytest.mark.parametrize("field", ["identifier", "telecom", "address", "photo"])
def test_ac058_rejects_a_patient_with_real_identifiers(field):
    bundle = copy.deepcopy(BUNDLE)
    bundle["entry"][0]["resource"][field] = [{"value": "x"}]
    with pytest.raises(FhirValidationError, match=field):
        validate_bundle(bundle)
