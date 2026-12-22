"""Pydantic request and response models.

One pair per entity in the approved data model, plus the placeholder every
generated route returns until it has been implemented. Every model is an ApiModel,
so its JSON uses camelCase names (app/api_model.py).
"""

from datetime import date, datetime
from typing import Literal

from app.api_model import ApiModel


class StubResponse(ApiModel):
    """What a generated route returns until someone implements it.

    A stub that returns a typed body rather than raising keeps the service
    startable and its OpenAPI document complete, so the frontend can be built
    against the agreed shape while the handlers are still being written.
    """

    endpoint: str
    status: str = "not_implemented"
    detail: str = "Scaffolded from the approved API spec; no behaviour yet."


class PersonaItem(ApiModel):
    """One hero patient in the persona picker."""

    name: str
    synth_hero_id: str
    available: bool
    unavailable_reason: str | None = None


class ClinicianRole(ApiModel):
    """One clinician role the demo user can take."""

    key: str
    label: str


class PersonaListResponse(ApiModel):
    patients: list[PersonaItem]
    roles: list[ClinicianRole]


class SessionCreate(ApiModel):
    """Start a session from a persona alone: no password."""

    persona: str


class CurrentPrincipal(ApiModel):
    """Who is acting: a patient persona or a clinician."""

    role: str
    persona: str
    patient: str | None = None
    expires_at: datetime


class SessionResponse(CurrentPrincipal):
    """A new session: the principal and its opaque token."""

    token: str


class CriterionResultRead(ApiModel):
    criterion_key: str
    label: str
    met: bool
    status: Literal["met", "not_met", "missing_data"] = "missing_data"
    points: int | None = None
    cited: list[dict]


class AssessmentRead(ApiModel):
    id: str
    patient_id: str
    pack: str
    tier: str
    spartan_points: int | None = None
    spartan_threshold: int | None = None
    alternative: str | None = None
    counter_evidence: list[dict] = []
    criteria: list[CriterionResultRead]
    what_we_need: list[str] = []


class PatientRiskItem(ApiModel):
    """A patient's risk tier with the reasons behind it. Clinician screens only."""

    synth_hero_id: str
    name: str
    tier: str
    reasons: list[CriterionResultRead]
    what_we_need: list[str] = []


class PatientRiskListResponse(ApiModel):
    patients: list[PatientRiskItem]


class ClinicianPatientItem(ApiModel):
    """One hero patient in the clinician list: tier or insufficient history, reason, history."""

    patient_id: str
    synth_hero_id: str
    name: str
    tier: str | None = None
    insufficient_history: bool
    reason: str
    months_of_history: int


class ClinicianPatientListResponse(ApiModel):
    patients: list[ClinicianPatientItem]


class TimelineItemRead(ApiModel):
    """One dated record or claim on the patient's timeline. Patient-safe: no tier, score or condition."""

    id: str
    item_date: date
    description: str
    provider: str | None = None
    source_tag: Literal["Record", "Insurance claim"]
    diagnosis_code: str | None = None
    claim_type: str | None = None
    focused: bool = False


class TimelineResponse(ApiModel):
    """The merged timeline of records and claims, in the stated order."""

    patient_id: str
    patient_name: str
    synthetic: bool = True
    order: Literal["asc", "desc"]
    focus: str | None = None
    items: list[TimelineItemRead] = []


class UserCreate(ApiModel):
    email: str
    role: str


class UserRead(ApiModel):
    id: str
    email: str
    role: str


class EvidenceItemRead(ApiModel):
    """One piece of evidence, dated, tagged with its source and linked to its timeline item."""

    label: str
    detail: str | None = None
    date: str | None = None
    source: str
    timeline_item_id: str | None = None
    rank: int | None = None


class ConflictingLabelRead(ApiModel):
    """A label in the record that may not fit, with its date, source and why it may not fit."""

    label: str
    date: str | None = None
    source: str
    explanation: str


class WorkupSuggestionRead(ApiModel):
    """A suggested next step, worded as decision support only."""

    text: str
    reason: str | None = None
    evidence: list[EvidenceItemRead] = []


class CodeListRead(ApiModel):
    """One ICD-10 or LOINC code list, labelled with its review status."""

    key: str
    system: Literal["ICD-10", "LOINC"]
    review_status: str
    codes: list[str] = []
    text_terms: list[str] = []


class CodeListsResponse(ApiModel):
    """The provisional code lists of a condition pack, read-only."""

    pack: str
    version: str
    review_status: str
    code_lists: list[CodeListRead] = []


class CaseTierBlock(ApiModel):
    """The first block of the case page: the tier (or 'Insufficient history') and its one-line reason."""

    tier: str
    reason: str


class CaseSummaryResponse(ApiModel):
    """The one-page case summary built from the patient's latest assessment."""

    tier_block: CaseTierBlock
    patient_id: str
    patient_name: str
    top_evidence: list[EvidenceItemRead] = []
    evidence_for: list[EvidenceItemRead] = []
    evidence_against: list[EvidenceItemRead] = []
    no_evidence_against_found: bool = False
    conflicting_labels: list[ConflictingLabelRead] = []
    criteria: list[CriterionResultRead] = []
    spartan_points: int | None = None
    spartan_threshold: int | None = None
    alternative: str | None = None
    suggested_workup: list[WorkupSuggestionRead] = []
    what_we_need: list[str] = []
    summary_notes: list[str] = []
    disclaimer: str
