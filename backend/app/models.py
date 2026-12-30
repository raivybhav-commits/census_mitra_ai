from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(180), nullable=False)
    role = Column(String(40), nullable=False, default="analyst")  # super_admin, content_admin, reviewer, analyst
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_login_at = Column(DateTime(timezone=True), nullable=True)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(300), nullable=False)
    source_org = Column(String(200), nullable=False, default="Census of India (Public Reference)")
    source_url = Column(String(500), nullable=True)
    category = Column(String(80), nullable=False, default="general")
    language = Column(String(10), nullable=False, default="en")
    jurisdiction = Column(String(120), nullable=False, default="India / Kasaragod Pilot")
    version = Column(String(32), nullable=False, default="1.0")
    status = Column(String(32), nullable=False, default="approved", index=True)  # draft, approved, archived
    is_demo = Column(Boolean, default=True, nullable=False)
    raw_content = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    content_hash = Column(String(64), nullable=True)
    chunk_count = Column(Integer, default=0, nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    token_count = Column(Integer, nullable=False, default=0)
    language = Column(String(10), nullable=False, default="en")
    # JSON-serialized normalized vector / sparse token weights for portable storage;
    # pgvector deployment uses Alembic pgvector column migration.
    embedding_json = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    document = relationship("Document", back_populates="chunks")


class FAQ(Base):
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(80), nullable=False, default="general")
    question_en = Column(Text, nullable=False)
    answer_en = Column(Text, nullable=False)
    question_ml = Column(Text, nullable=False)
    answer_ml = Column(Text, nullable=False)
    question_kn = Column(Text, nullable=False)
    answer_kn = Column(Text, nullable=False)
    source_title = Column(String(255), nullable=True)
    source_url = Column(String(500), nullable=True)
    status = Column(String(32), nullable=False, default="approved", index=True)
    is_demo = Column(Boolean, default=True, nullable=False)
    version = Column(String(32), nullable=False, default="1.0")
    display_order = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class Announcement(Base):
    __tablename__ = "announcements"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(180), unique=True, nullable=False, index=True)
    category = Column(String(80), nullable=False, default="pilot_update")
    jurisdiction = Column(String(120), nullable=False, default="Kasaragod, Kerala")
    title_en = Column(String(300), nullable=False)
    summary_en = Column(Text, nullable=False)
    body_en = Column(Text, nullable=False)
    title_ml = Column(String(300), nullable=False)
    summary_ml = Column(Text, nullable=False)
    body_ml = Column(Text, nullable=False)
    title_kn = Column(String(300), nullable=False)
    summary_kn = Column(Text, nullable=False)
    body_kn = Column(Text, nullable=False)
    source_label = Column(String(220), nullable=False, default="DEMO Pilot Notice")
    source_url = Column(String(500), nullable=True)
    status = Column(String(32), nullable=False, default="draft", index=True)  # draft, pending_review, published, rejected, archived
    priority = Column(String(24), nullable=False, default="normal")  # high, normal, info
    is_demo = Column(Boolean, default=True, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    reviewer_note = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    versions = relationship("AnnouncementVersion", back_populates="announcement", cascade="all, delete-orphan")


class AnnouncementVersion(Base):
    __tablename__ = "announcement_versions"

    id = Column(Integer, primary_key=True, index=True)
    announcement_id = Column(Integer, ForeignKey("announcements.id", ondelete="CASCADE"), nullable=False, index=True)
    version = Column(Integer, nullable=False)
    status = Column(String(32), nullable=False)
    title_en = Column(String(300), nullable=False)
    note = Column(Text, nullable=True)
    changed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    announcement = relationship("Announcement", back_populates="versions")


class MythEntry(Base):
    __tablename__ = "myths"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(80), nullable=False, default="privacy")
    verdict = Column(String(32), nullable=False, index=True)  # supported, contradicted, misleading, unverified
    claim_en = Column(Text, nullable=False)
    explanation_en = Column(Text, nullable=False)
    claim_ml = Column(Text, nullable=False)
    explanation_ml = Column(Text, nullable=False)
    claim_kn = Column(Text, nullable=False)
    explanation_kn = Column(Text, nullable=False)
    evidence_summary = Column(Text, nullable=False)
    source_title = Column(String(255), nullable=True)
    source_url = Column(String(500), nullable=True)
    status = Column(String(32), nullable=False, default="approved", index=True)
    is_demo = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class LearningCard(Base):
    __tablename__ = "learning_cards"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(80), nullable=False, default="basics")
    difficulty = Column(String(32), nullable=False, default="beginner")
    front_en = Column(Text, nullable=False)
    back_en = Column(Text, nullable=False)
    front_ml = Column(Text, nullable=False)
    back_ml = Column(Text, nullable=False)
    front_kn = Column(Text, nullable=False)
    back_kn = Column(Text, nullable=False)
    icon_name = Column(String(60), nullable=False, default="book-open")
    accent_color = Column(String(20), nullable=False, default="#2878E5")
    display_order = Column(Integer, default=0, nullable=False)
    is_demo = Column(Boolean, default=True, nullable=False)


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    category = Column(String(80), nullable=False, default="basics")
    difficulty = Column(String(32), nullable=False, default="beginner")
    title_en = Column(String(240), nullable=False)
    description_en = Column(Text, nullable=False)
    title_ml = Column(String(240), nullable=False)
    description_ml = Column(Text, nullable=False)
    title_kn = Column(String(240), nullable=False)
    description_kn = Column(Text, nullable=False)
    is_published = Column(Boolean, default=True, nullable=False)
    is_demo = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    questions = relationship("QuizQuestion", back_populates="quiz", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False, index=True)
    question_en = Column(Text, nullable=False)
    options_en_json = Column(Text, nullable=False)
    explanation_en = Column(Text, nullable=False)
    question_ml = Column(Text, nullable=False)
    options_ml_json = Column(Text, nullable=False)
    explanation_ml = Column(Text, nullable=False)
    question_kn = Column(Text, nullable=False)
    options_kn_json = Column(Text, nullable=False)
    explanation_kn = Column(Text, nullable=False)
    correct_index = Column(Integer, nullable=False, default=0)
    display_order = Column(Integer, default=0, nullable=False)

    quiz = relationship("Quiz", back_populates="questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False, index=True)
    language = Column(String(10), nullable=False, default="en")
    score = Column(Integer, nullable=False)
    total_questions = Column(Integer, nullable=False)
    percentage = Column(Float, nullable=False)
    client_hash = Column(String(32), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class FeedbackEntry(Base):
    __tablename__ = "feedback_entries"

    id = Column(Integer, primary_key=True, index=True)
    module = Column(String(60), nullable=False, index=True)
    language = Column(String(10), nullable=False, default="en")
    rating = Column(Integer, nullable=False)  # 1 (helpful/low) to 5
    comment = Column(Text, nullable=True)
    status = Column(String(24), nullable=False, default="new")  # new, reviewed
    client_hash = Column(String(32), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class InteractionLog(Base):
    """Privacy-conscious aggregate interaction telemetry (no raw PII or sensitive text)."""
    __tablename__ = "interaction_logs"

    id = Column(Integer, primary_key=True, index=True)
    module = Column(String(60), nullable=False, index=True)
    agent_name = Column(String(60), nullable=True)
    language = Column(String(10), nullable=False, default="en", index=True)
    outcome = Column(String(40), nullable=False, default="ok")  # ok, insufficient_evidence, blocked_pii, supported, contradicted, misleading, unverified
    provider_mode = Column(String(24), nullable=False, default="demo")
    latency_ms = Column(Integer, default=0, nullable=False)
    client_hash = Column(String(32), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    actor_email = Column(String(255), nullable=True)
    actor_role = Column(String(40), nullable=True)
    action = Column(String(120), nullable=False)
    resource_type = Column(String(80), nullable=False)
    resource_id = Column(String(64), nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class ContactInquiry(Base):
    __tablename__ = "contact_inquiries"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(120), nullable=False)
    language = Column(String(10), nullable=False, default="en")
    message = Column(Text, nullable=False)
    consent_given = Column(Boolean, default=False, nullable=False)
    status = Column(String(24), nullable=False, default="open")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SystemSetting(Base):
    __tablename__ = "system_settings"

    key = Column(String(120), primary_key=True)
    value = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
