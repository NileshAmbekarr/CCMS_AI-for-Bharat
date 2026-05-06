"""
JudgeAI CCMS — SQLAlchemy ORM Models
Defines the dual-schema trust boundary: drafts (unverified) / records (verified).
"""

import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Text, DateTime, Float, Integer, Date,
    ForeignKey, Index, CheckConstraint
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base


# ─────────────────────────────────────────────────────────────
# PUBLIC SCHEMA — Shared tables
# ─────────────────────────────────────────────────────────────

class User(Base):
    """System users with role-based access control."""
    __tablename__ = "users"
    __table_args__ = {"schema": "public"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(Text, nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(
        String(20),
        CheckConstraint("role IN ('UPLOADER', 'REVIEWER', 'VIEWER')"),
        nullable=False
    )
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class AuditLog(Base):
    """
    Immutable audit trail of all verification actions.
    Tracks AI original value vs human edits for accountability.
    """
    __tablename__ = "audit_log"
    __table_args__ = {"schema": "public"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    extraction_id = Column(UUID(as_uuid=True), nullable=False)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("public.users.id"))
    action = Column(String(30), nullable=False)  # field_approve, field_edit, field_reject, submit
    field_name = Column(String(100))
    ai_original_value = Column(Text)
    human_edited_value = Column(Text)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    reviewer = relationship("User", foreign_keys=[reviewer_id])


# ─────────────────────────────────────────────────────────────
# DRAFTS SCHEMA — Unverified AI output
# ─────────────────────────────────────────────────────────────

class DraftCase(Base):
    """
    Uploaded PDF and its raw text extraction.
    Lives in the drafts schema — never visible to VIEWER role.
    """
    __tablename__ = "cases"
    __table_args__ = {"schema": "drafts"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pdf_filename = Column(Text, nullable=False)
    pdf_storage_path = Column(Text, nullable=False)
    pdf_type = Column(
        String(20),
        CheckConstraint("pdf_type IN ('digital', 'scanned')"),
    )
    raw_text_json = Column(JSONB)  # [{page, text, bboxes: [{x0,y0,x1,y1,text}]}]
    total_pages = Column(Integer)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("public.users.id"))
    uploaded_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    processing_status = Column(
        String(30),
        CheckConstraint(
            "processing_status IN ('queued', 'extracting_text', 'text_extracted', "
            "'ai_processing', 'extracted', 'extraction_failed')"
        ),
        default="queued"
    )
    error_message = Column(Text)
    mock_cis_data = Column(JSONB)

    # Relationships
    uploader = relationship("User", foreign_keys=[uploaded_by])
    extraction = relationship("DraftExtraction", back_populates="case", uselist=False)


class DraftExtraction(Base):
    """
    AI extraction result with confidence scores.
    Pending human verification before promotion to records schema.
    """
    __tablename__ = "extractions"
    __table_args__ = (
        Index("idx_extractions_review_status", "review_status"),
        {"schema": "drafts"},
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_id = Column(UUID(as_uuid=True), ForeignKey("drafts.cases.id", ondelete="CASCADE"), unique=True)
    extracted_json = Column(JSONB, nullable=False)
    prompt_version = Column(Text, nullable=False)
    extraction_run_1 = Column(JSONB)
    extraction_run_2 = Column(JSONB)
    overall_confidence = Column(Float)
    review_status = Column(
        String(30),
        CheckConstraint(
            "review_status IN ('pending_review', 'in_review', 'verified', 'rejected')"
        ),
        default="pending_review"
    )
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("public.users.id"))
    field_decisions = Column(JSONB, default=dict)
    extracted_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    case = relationship("DraftCase", back_populates="extraction")
    reviewer = relationship("User", foreign_keys=[reviewer_id])


# ─────────────────────────────────────────────────────────────
# RECORDS SCHEMA — Verified only (dashboard reads ONLY from here)
# ─────────────────────────────────────────────────────────────

class VerifiedCase(Base):
    """
    Human-verified court case record.
    This is the ONLY table the dashboard API queries.
    Trust boundary enforced at the data layer.
    """
    __tablename__ = "cases"
    __table_args__ = (
        Index("idx_records_cases_department", "responsible_department"),
        Index("idx_records_cases_deadline", "appeal_deadline"),
        Index("idx_records_cases_urgency", "urgency_flag"),
        {"schema": "records"},
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    case_number = Column(Text, nullable=False)
    case_title = Column(Text, nullable=False)
    court = Column(Text)
    date_of_order = Column(Date, nullable=False)
    parties_petitioner = Column(Text)
    parties_respondent = Column(Text)
    key_directions = Column(JSONB, nullable=False)
    action_type = Column(
        String(30),
        CheckConstraint("action_type IN ('compliance', 'appeal', 'information')"),
    )
    responsible_department = Column(Text)
    appeal_deadline = Column(Date)
    urgency_flag = Column(
        String(20),
        CheckConstraint("urgency_flag IN ('urgent', 'watch', 'normal')"),
    )
    verified_by = Column(UUID(as_uuid=True), ForeignKey("public.users.id"))
    verified_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    reviewer_notes = Column(Text)
    draft_case_id = Column(UUID(as_uuid=True), ForeignKey("drafts.cases.id"))
    pdf_storage_path = Column(Text, nullable=False)

    # Relationships
    verifier = relationship("User", foreign_keys=[verified_by])
