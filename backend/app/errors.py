"""Error codes the API returns: one constant for each, with its HTTP status and message."""

from typing import NamedTuple


class ErrorCode(NamedTuple):
    code: str
    status: int
    message: str


PERSONA_NOT_FOUND = ErrorCode(
    "PERSONA_NOT_FOUND", 400, "This persona is not one of the demo personas."
)
PERSONA_UNAVAILABLE = ErrorCode(
    "PERSONA_UNAVAILABLE", 400, "This persona is unavailable and cannot be selected."
)
NOT_SIGNED_IN = ErrorCode("NOT_SIGNED_IN", 401, "No one is signed in.")
PATIENT_NOT_FOUND = ErrorCode("PATIENT_NOT_FOUND", 404, "This patient does not exist.")
TIMELINE_ITEM_NOT_FOUND = ErrorCode(
    "TIMELINE_ITEM_NOT_FOUND", 404, "This timeline entry does not exist for this patient."
)
CLINICIANS_ONLY = ErrorCode("CLINICIANS_ONLY", 403, "Only clinicians can read the case.")
NOT_YOUR_DATA = ErrorCode("NOT_YOUR_DATA", 403, "A patient can open only their own timeline.")
CLINICIAN_ONLY = ErrorCode("CLINICIAN_ONLY", 403, "Clinicians only.")
