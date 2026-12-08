from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.repositories.misc_repository import SettingRepository

router = APIRouter(prefix="/settings", tags=["Settings"])


class SettingUpsert(BaseModel):
    key: str
    value: dict[str, Any]


@router.get("/{key}")
async def get_setting(key: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    repo = SettingRepository(db)
    setting = await repo.get_by_key(user.id, key)
    return {"key": key, "value": setting.value if setting else None}


@router.put("")
async def upsert_setting(
    payload: SettingUpsert, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    repo = SettingRepository(db)
    existing = await repo.get_by_key(user.id, payload.key)
    if existing:
        existing.value = payload.value
        await db.commit()
        return {"key": payload.key, "value": existing.value}
    setting = await repo.create(user_id=user.id, key=payload.key, value=payload.value)
    await db.commit()
    return {"key": setting.key, "value": setting.value}
