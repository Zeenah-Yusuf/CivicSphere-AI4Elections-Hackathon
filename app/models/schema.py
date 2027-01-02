from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PollingUnit(Base):
    __tablename__ = "polling_units"
    pu_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    zone: Mapped[str] = mapped_column(String(40))
    state: Mapped[str] = mapped_column(String(40), index=True)
    lga: Mapped[str] = mapped_column(String(80), index=True)
    ward: Mapped[str] = mapped_column(String(80), index=True)
    settlement: Mapped[str] = mapped_column(String(20))
    registered_voters: Mapped[int] = mapped_column(Integer)
    accessible_venue: Mapped[bool] = mapped_column(Boolean)
    has_grid_power: Mapped[bool] = mapped_column(Boolean)
    network_coverage: Mapped[str] = mapped_column(String(20))
    distance_to_lga_hq_km: Mapped[float] = mapped_column(Float)
    climate_risk: Mapped[str] = mapped_column(String(10))  # SYNTHETIC, not a forecast


class CorpusDoc(Base):
    __tablename__ = "corpus_docs"
    __table_args__ = (UniqueConstraint("faq_id", "language"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    faq_id: Mapped[str] = mapped_column(String(20), index=True)
    topic: Mapped[str] = mapped_column(String(60))
    language: Mapped[str] = mapped_column(String(5))
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    source: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_date: Mapped[str | None] = mapped_column(String(20), nullable=True)
    review_status: Mapped[str] = mapped_column(String(40))
    embedding: Mapped[list | None] = mapped_column(JSONB, nullable=True)


class Claim(Base):
    __tablename__ = "claims"
    claim_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    text: Mapped[str] = mapped_column(Text)
    label: Mapped[str] = mapped_column(String(20))
    language: Mapped[str] = mapped_column(String(5), index=True)
    channel: Mapped[str] = mapped_column(String(30))
    synthetic_media_attached: Mapped[bool] = mapped_column(Boolean)
    spread_score: Mapped[int] = mapped_column(Integer)
    embedding: Mapped[list | None] = mapped_column(JSONB, nullable=True)


class Result(Base):
    __tablename__ = "results"
    pu_id: Mapped[str] = mapped_column(ForeignKey("polling_units.pu_id"), primary_key=True)
    registered_voters: Mapped[int] = mapped_column(Integer)
    accredited_voters: Mapped[int] = mapped_column(Integer)
    votes_a: Mapped[int] = mapped_column(Integer)
    votes_b: Mapped[int] = mapped_column(Integer)
    votes_c: Mapped[int] = mapped_column(Integer)
    votes_d: Mapped[int] = mapped_column(Integer)
    votes_e: Mapped[int] = mapped_column(Integer)
    rejected_votes: Mapped[int] = mapped_column(Integer)


class ResultFlag(Base):
    __tablename__ = "result_flags"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pu_id: Mapped[str] = mapped_column(ForeignKey("polling_units.pu_id"), index=True)
    rule: Mapped[str] = mapped_column(String(60))
    explanation: Mapped[str] = mapped_column(Text)
    benign_explanations: Mapped[list] = mapped_column(JSONB, default=list)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Report(Base):
    __tablename__ = "reports"
    incident_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    state: Mapped[str] = mapped_column(String(40))
    lga: Mapped[str] = mapped_column(String(80))
    pu_id: Mapped[str | None] = mapped_column(ForeignKey("polling_units.pu_id"), nullable=True, index=True)
    category: Mapped[str] = mapped_column(String(60), index=True)
    description: Mapped[str] = mapped_column(Text)
    severity_0_4: Mapped[int] = mapped_column(Integer)
    reporter_type: Mapped[str] = mapped_column(String(30))
    verified: Mapped[bool] = mapped_column(Boolean)
    has_photo_evidence: Mapped[bool] = mapped_column(Boolean)
    status: Mapped[str] = mapped_column(String(20), default="received")
    receipt_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    outcome_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class ReviewItem(Base):
    __tablename__ = "review_items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_module: Mapped[str] = mapped_column(String(20), index=True)  # claim|result|observe|shield
    ref_id: Mapped[str] = mapped_column(String(40))
    pu_id: Mapped[str | None] = mapped_column(ForeignKey("polling_units.pu_id"), nullable=True, index=True)
    priority: Mapped[float] = mapped_column(Float, default=0.0)
    summary: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="open", index=True)
    reviewer_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Advisory(Base):
    __tablename__ = "advisories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pu_id: Mapped[str] = mapped_column(ForeignKey("polling_units.pu_id"), index=True)
    kind: Mapped[str] = mapped_column(String(30))  # climate|verification|access
    message: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(60))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class EvidenceLog(Base):
    __tablename__ = "evidence_log"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    actor: Mapped[str] = mapped_column(String(60))
    action: Mapped[str] = mapped_column(String(60))
    payload: Mapped[dict] = mapped_column(JSONB)
    prev_hash: Mapped[str] = mapped_column(String(64))
    hash: Mapped[str] = mapped_column(String(64), unique=True)


class EvidencePhoto(Base):
    __tablename__ = "evidence_photos"
    photo_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    module: Mapped[str] = mapped_column(String(20))  # observe|claim
    ref_id: Mapped[str] = mapped_column(String(40))
    review_item_id: Mapped[int] = mapped_column(Integer, index=True)
    size_bytes: Mapped[int] = mapped_column(Integer)
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class LawSection(Base):
    """One numbered section of a law, stored word for word (Electoral Act 2026). Shown by "Look up the law"."""
    __tablename__ = "law_sections"
    __table_args__ = (UniqueConstraint("doc", "section"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    doc: Mapped[str] = mapped_column(String(60))
    section: Mapped[int] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(Text)
    part: Mapped[str | None] = mapped_column(Text, nullable=True)
    page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    text: Mapped[str] = mapped_column(Text)


class LawChunk(Base):
    """A searchable piece of a section (a few subsections), with its embedding."""
    __tablename__ = "law_chunks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    section_id: Mapped[int] = mapped_column(ForeignKey("law_sections.id", ondelete="CASCADE"), index=True)
    chunk_no: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list | None] = mapped_column(JSONB, nullable=True)
