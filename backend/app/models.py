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


class LoadRun(Base):
    __tablename__ = "load_run"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    persona_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    messages: Mapped[list] = mapped_column(JSON, nullable=False)
    ran_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class TimelineItem(Base):
    __tablename__ = "timeline_item"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, nullable=False)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patient.id"), nullable=False, index=True)
    source_tag: Mapped[str] = mapped_column(String(32), nullable=False)
    fhir_resource_id: Mapped[str | None] = mapped_column(
        ForeignKey("fhir_resource.id"), nullable=True
    )
    item_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    provider: Mapped[str | None] = mapped_column(String(255), nullable=True)
