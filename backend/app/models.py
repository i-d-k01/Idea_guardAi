import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import relationship
from app.config import settings
from app.database import Base

if settings.DATABASE_URL.startswith("sqlite"):
    VectorType = JSON
else:
    from pgvector.sqlalchemy import Vector
    VectorType = Vector(384)


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="student")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    proposals = relationship("Proposal", back_populates="owner", cascade="all, delete-orphan")

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


class Proposal(Base):
    __tablename__ = "proposals"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    title = Column(String(200), nullable=False, index=True)
    problem_statement = Column(Text, nullable=False)
    proposed_solution = Column(Text, nullable=False)
    core_features = Column(JSON, nullable=False, default=list)
    technology_stack = Column(JSON, nullable=False, default=list)
    target_users = Column(Text, nullable=False)
    implementation_approach = Column(Text, nullable=False)
    combined_embedding = Column(VectorType, nullable=False)
    problem_embedding = Column(VectorType, nullable=False)
    solution_embedding = Column(VectorType, nullable=False)
    content_hash = Column(String(64), unique=True, nullable=False, index=True)
    status = Column(String(20), nullable=False, default="indexed")
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    owner = relationship("User", back_populates="proposals")


class SimilarityReport(Base):
    __tablename__ = "similarity_reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    source_proposal_id = Column(String(36), ForeignKey("proposals.id", ondelete="CASCADE"), nullable=True)
    requested_by_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    overall_max_similarity = Column(Float, nullable=False, default=0.0)
    matches_json = Column(JSON, nullable=False, default=list)
    llm_explanation = Column(JSON, nullable=False, default=dict)
    differentiation_recommendations = Column(JSON, nullable=False, default=list)
    is_fallback_deterministic = Column(Boolean, nullable=False, default=False)
    processing_time_ms = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class AIAuditLog(Base):
    __tablename__ = "ai_audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    endpoint = Column(String(100), nullable=False)
    scope_decision = Column(String(30), nullable=False)
    prompt_injection_detected = Column(Boolean, nullable=False, default=False)
    tokens_used = Column(Integer, nullable=False, default=0)
    latency_ms = Column(Integer, nullable=False, default=0)
    status_code = Column(Integer, nullable=False, default=200)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
