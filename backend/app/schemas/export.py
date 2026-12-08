from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ExportRequest(BaseModel):
    search_id: str
    file_type: str = Field(pattern="^(csv|xlsx)$")
    lead_ids: Optional[list[str]] = Field(
        default=None, description="Optional subset of lead IDs; omit to export the whole search."
    )


class ExportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    search_id: Optional[str]
    file_type: str
    row_count: int
    created_at: datetime
    download_url: str
