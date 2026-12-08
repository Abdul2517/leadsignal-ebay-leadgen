from __future__ import annotations

from typing import List, Optional

from sqlalchemy import Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPKMixin


class Lead(UUIDPKMixin, TimestampMixin, Base):
    """A public eBay business seller discovered by a search, plus any public enrichment data."""

    __tablename__ = "leads"

    search_id: Mapped[str] = mapped_column(ForeignKey("searches.id", ondelete="CASCADE"), nullable=False, index=True)

    # Data sourced directly from eBay's public Browse API
    ebay_username: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    store_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ebay_store_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    feedback_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    positive_feedback_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Publicly discoverable enrichment data (all nullable — never fabricated)
    website_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    public_email: Mapped[Optional[str]] = mapped_column(String(320), nullable=True)
    public_phone: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    linkedin_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    enrichment_status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    enrichment_sources: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    raw_ebay_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    search: Mapped["Search"] = relationship(back_populates="leads")  # noqa: F821
    scores: Mapped[List["LeadScore"]] = relationship(back_populates="lead", cascade="all, delete-orphan")
    email_drafts: Mapped[List["EmailDraft"]] = relationship(back_populates="lead", cascade="all, delete-orphan")


class LeadScore(UUIDPKMixin, TimestampMixin, Base):
    """AI-generated lead quality score."""

    __tablename__ = "lead_scores"

    lead_id: Mapped[str] = mapped_column(ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    score: Mapped[int] = mapped_column(Integer, nullable=False)  # 0-100
    grade: Mapped[str] = mapped_column(String(2), nullable=False)  # A / B / C / D / F
    reasoning: Mapped[str] = mapped_column(Text, nullable=False)
    signals: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    model_used: Mapped[str] = mapped_column(String(64), nullable=False)

    lead: Mapped["Lead"] = relationship(back_populates="scores")


class EmailDraft(UUIDPKMixin, TimestampMixin, Base):
    """AI-generated personalized cold outreach email for a lead."""

    __tablename__ = "email_drafts"

    lead_id: Mapped[str] = mapped_column(ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    subject: Mapped[str] = mapped_column(String(500), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    tone: Mapped[str] = mapped_column(String(32), default="professional", nullable=False)
    model_used: Mapped[str] = mapped_column(String(64), nullable=False)

    lead: Mapped["Lead"] = relationship(back_populates="email_drafts")
