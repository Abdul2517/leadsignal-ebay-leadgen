from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class LeadScoreSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    score: int
    grade: str


class LeadRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    search_id: str
    ebay_username: str
    store_name: Optional[str]
    ebay_store_url: Optional[str]
    category: Optional[str]
    feedback_score: Optional[int]
    positive_feedback_percent: Optional[float]
    location: Optional[str]
    website_url: Optional[str]
    public_email: Optional[str]
    public_phone: Optional[str]
    linkedin_url: Optional[str]
    enrichment_status: str
    created_at: datetime
    latest_score: Optional[LeadScoreSummary] = None


class LeadScoreRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    lead_id: str
    score: int
    grade: str
    reasoning: str
    model_used: str
    created_at: datetime


class EmailDraftRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    lead_id: str
    subject: str
    body: str
    tone: str
    model_used: str
    created_at: datetime


class EmailDraftRequest(BaseModel):
    tone: str = Field(default="professional", pattern="^(professional|friendly|direct|consultative)$")
    sender_name: str = Field(min_length=1, max_length=255)
    sender_company: str = Field(min_length=1, max_length=255)
    value_proposition: str = Field(
        min_length=1,
        max_length=1000,
        description="What you're offering the seller, e.g. 'a 3PL fulfillment service that cuts shipping costs 20%'",
    )


class LeadFilterParams(BaseModel):
    search_id: Optional[str] = None
    min_score: Optional[int] = Field(default=None, ge=0, le=100)
    has_email: Optional[bool] = None
    has_phone: Optional[bool] = None
    has_website: Optional[bool] = None
    category: Optional[str] = None
    query: Optional[str] = None
    sort_by: str = Field(default="created_at", pattern="^(created_at|feedback_score|score|store_name)$")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=25, ge=1, le=100)
