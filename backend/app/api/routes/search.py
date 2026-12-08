from __future__ import annotations

import math

from fastapi import APIRouter, BackgroundTasks, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models.user import User
from app.repositories.search_repository import SearchHistoryRepository, SearchRepository
from app.schemas.search import SearchCreate, SearchHistoryRead, SearchRead
from app.services.search_service import SearchService

router = APIRouter(prefix="/searches", tags=["Searches"])


@router.post("", response_model=SearchRead, status_code=201)
async def create_search(
    payload: SearchCreate,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = SearchService(db)
    search = await service.create_search(user.id, payload)
    await db.commit()
    background_tasks.add_task(service.run_search, search.id)
    return search


@router.get("")
async def list_searches(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = SearchRepository(db)
    offset = (page - 1) * page_size
    items = await repo.list_for_user(user.id, offset=offset, limit=page_size)
    total = await repo.count()
    return {
        "items": [SearchRead.model_validate(i) for i in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, math.ceil(total / page_size)),
    }


@router.get("/{search_id}", response_model=SearchRead)
async def get_search(search_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    repo = SearchRepository(db)
    search = await repo.get(search_id)
    if not search or search.user_id != user.id:
        raise NotFoundError("Search not found.")
    return search


@router.get("/history/all")
async def list_search_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = SearchHistoryRepository(db)
    offset = (page - 1) * page_size
    items = await repo.list_for_user(user.id, offset=offset, limit=page_size)
    return {"items": [SearchHistoryRead.model_validate(i) for i in items], "page": page, "page_size": page_size}
