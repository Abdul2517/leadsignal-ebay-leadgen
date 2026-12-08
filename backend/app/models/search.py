from __future__ import annotations

import enum
from typing import List, Optional

from sqlalchemy import Enum, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPKMixin


class SearchStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Search(UUIDPKMixin, TimestampMixin, Base):
    """A seller-search job: a query executed against the eBay Browse API."""

    __tablename__ = "searches"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    query: Mapped[str] = mapped_column(String(500), nullable=False)
    category_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    filters: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    status: Mapped[SearchStatus] = mapped_column(
        Enum(SearchStatus, native_enum=False), default=SearchStatus.PENDING, nullable=False
    )
    result_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_message: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

    user: Mapped["User"] = relationship(back_populates="searches")  # noqa: F821
    leads: Mapped[List["Lead"]] = relationship(back_populates="search", cascade="all, delete-orphan")  # noqa: F821
    history_entries: Mapped[List["SearchHistory"]] = relationship(
        back_populates="search", cascade="all, delete-orphan"
    )


class SearchHistory(UUIDPKMixin, TimestampMixin, Base):
    """Lightweight audit trail of search executions, kept even if the parent Search is pruned."""

    __tablename__ = "search_history"

    search_id: Mapped[Optional[str]] = mapped_column(
        ForeignKey("searches.id", ondelete="SET NULL"), nullable=True, index=True
    )
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    query_snapshot: Mapped[str] = mapped_column(String(500), nullable=False)
    result_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    search: Mapped[Optional["Search"]] = relationship(back_populates="history_entries")
