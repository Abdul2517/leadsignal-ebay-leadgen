from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SearchCreate(BaseModel):
    query: str = Field(min_length=1, max_length=500, description="Seller/business keyword, e.g. 'wholesale electronics'")
    category_id: Optional[str] = Field(default=None, description="eBay category ID to restrict the search")
    min_feedback_score: Optional[int] = Field(default=None, ge=0)
    location: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=200)


class SearchRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    query: str
    category_id: Optional[str]
    status: str
    result_count: int
    error_message: Optional[str]
    created_at: datetime


class SearchHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    search_id: Optional[str]
    query_snapshot: str
    result_count: int
    created_at: datetime


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    total_pages: int
