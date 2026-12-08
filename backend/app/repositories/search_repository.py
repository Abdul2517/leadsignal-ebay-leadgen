from __future__ import annotations

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.search import Search, SearchHistory
from app.repositories.base import BaseRepository


class SearchRepository(BaseRepository[Search]):
    model = Search

    async def list_for_user(self, user_id: str, offset: int = 0, limit: int = 25):
        result = await self.db.execute(
            select(Search)
            .where(Search.user_id == user_id)
            .order_by(desc(Search.created_at))
            .offset(offset)
            .limit(limit)
        )
        return result.scalars().all()


class SearchHistoryRepository(BaseRepository[SearchHistory]):
    model = SearchHistory

    async def list_for_user(self, user_id: str, offset: int = 0, limit: int = 25):
        result = await self.db.execute(
            select(SearchHistory)
            .where(SearchHistory.user_id == user_id)
            .order_by(desc(SearchHistory.created_at))
            .offset(offset)
            .limit(limit)
        )
        return result.scalars().all()
