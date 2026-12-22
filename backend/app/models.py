"""SQLAlchemy models: one class per entity in the approved data model."""

from datetime import date, datetime

from sqlalchemy import JSON, Boolean, CheckConstraint, Date, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)


class Patient(Base):
    __tablename__ = "patient"
    __table_args__ = (CheckConstraint("is_synthetic = true", name="ck_patient_synthetic"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    persona_id: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    sex: Mapped[str | None] = mapped_column(String(16), nullable=True)
    is_synthetic: Mapped[bool] = mapped_column(Boolean, nullable=False)
    loaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class DemoPersona(Base):
    __tablename__ = "demo_persona"

    persona_id: Mapped[str] = mapped_column(String(32), primary_key=True, nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    available: Mapped[bool] = mapped_column(Boolean, nullable=False)
    unavailable_reason: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class PersonaSession(Base):
    """A server-side session. Only the SHA-256 of the opaque token is stored."""

    __tablename__ = "session"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    persona_id: Mapped[str] = mapped_column(String(32), nullable=False)
    patient: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class FhirBundle(Base):
    __tablename__ = "fhir_bundle"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patient.id"), nullable=False, index=True)
    source_file: Mapped[str] = mapped_column(String(255), nullable=False)
    raw: Mapped[dict] = mapped_column(JSON, nullable=False)


class FhirResource(Base):
    __tablename__ = "fhir_resource"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    bundle_id: Mapped[str] = mapped_column(ForeignKey("fhir_bundle.id"), nullable=False, index=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patient.id"), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False)
    fhir_id: Mapped[str] = mapped_column(String(128), nullable=False)
    effective_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    evidence_eligible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    raw: Mapped[dict] = mapped_column(JSON, nullable=False)


class ExtractedFinding(Base):
    __tablename__ = "extracted_finding"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    fhir_resource_id: Mapped[str] = mapped_column(
        ForeignKey("fhir_resource.id"), nullable=False, index=True
    )
    patient_id: Mapped[str] = mapped_column(ForeignKey("patient.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    label: Mapped[str] = mapped_column(String(128), nullable=False)
    negated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    laterality: Mapped[str | None] = mapped_column(String(32), nullable=True)
    snippet: Mapped[str] = mapped_column(String(500), nullable=False)
    method: Mapped[str] = mapped_column(String(16), nullable=False)


class Assessment(Base):
    __tablename__ = "assessment"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patient.id"), nullable=False, index=True)
    pack: Mapped[str] = mapped_column(String(32), nullable=False)
    tier: Mapped[str] = mapped_column(String(32), nullable=False)
    spartan_points: Mapped[int | None] = mapped_column(nullable=True)
    spartan_threshold: Mapped[int | None] = mapped_column(nullable=True)
    alternative: Mapped[str | None] = mapped_column(String(255), nullable=True)
    counter_evidence: Mapped[list | None] = mapped_column(JSON, nullable=True)


class CriterionResult(Base):
    __tablename__ = "criterion_result"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    assessment_id: Mapped[str] = mapped_column(
        ForeignKey("assessment.id"), nullable=False, index=True
    )
    criterion_key: Mapped[str] = mapped_column(String(64), nullable=False)
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    met: Mapped[bool] = mapped_column(Boolean, nullable=False)
    points: Mapped[int | None] = mapped_column(nullable=True)
    cited: Mapped[list] = mapped_column(JSON, nullable=False)


class WorkupSuggestion(Base):
    __tablename__ = "workup_suggestion"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    assessment_id: Mapped[str] = mapped_column(
        ForeignKey("assessment.id"), nullable=False, index=True
    )
    text: Mapped[str] = mapped_column(String(255), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    evidence: Mapped[list] = mapped_column(JSON, nullable=False, default=list)


class LoadRun(Base):
    __tablename__ = "load_run"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    persona_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    messages: Mapped[list] = mapped_column(JSON, nullable=False)
    ran_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    source_kind: Mapped[str] = mapped_column(String(16), nullable=False, default="fhir")
    skipped_rows: Mapped[list] = mapped_column(JSON, nullable=False, default=list)


class ClaimLine(Base):
    __tablename__ = "claim_line"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patient.id"), nullable=False, index=True)
    load_run_id: Mapped[str] = mapped_column(ForeignKey("load_run.id"), nullable=False)
    row_number: Mapped[int] = mapped_column(nullable=False)
    source_file: Mapped[str] = mapped_column(String(255), nullable=False)
    service_date: Mapped[date] = mapped_column(Date, nullable=False)
    provider: Mapped[str | None] = mapped_column(String(255), nullable=True)
    diagnosis_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    claim_type: Mapped[str | None] = mapped_column(String(32), nullable=True)


class TimelineItem(Base):
    __tablename__ = "timeline_item"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patient.id"), nullable=False, index=True)
    source_tag: Mapped[str] = mapped_column(String(32), nullable=False)
    fhir_resource_id: Mapped[str | None] = mapped_column(
        ForeignKey("fhir_resource.id"), nullable=True
    )
    claim_line_id: Mapped[str | None] = mapped_column(ForeignKey("claim_line.id"), nullable=True)
    item_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    provider: Mapped[str | None] = mapped_column(String(255), nullable=True)
