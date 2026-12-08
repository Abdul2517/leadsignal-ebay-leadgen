from __future__ import annotations

from sqlalchemy import desc, select

from app.models.misc import AuditLog, Export, Setting
from app.repositories.base import BaseRepository


class ExportRepository(BaseRepository[Export]):
    model = Export

    async def list_for_user(self, user_id: str, offset: int = 0, limit: int = 25):
        result = await self.db.execute(
            select(Export)
            .where(Export.user_id == user_id)
            .order_by(desc(Export.created_at))
            .offset(offset)
            .limit(limit)
        )
        return result.scalars().all()


class AuditLogRepository(BaseRepository[AuditLog]):
    model = AuditLog

    async def log(self, action: str, user_id: str | None = None, entity_type: str | None = None,
                   entity_id: str | None = None, ip_address: str | None = None, **metadata):
        return await self.create(
            action=action,
            user_id=user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            ip_address=ip_address,
            log_metadata=metadata or None,
        )

    async def list_recent(self, limit: int = 100):
        result = await self.db.execute(select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit))
        return result.scalars().all()


class SettingRepository(BaseRepository[Setting]):
    model = Setting

    async def get_by_key(self, user_id: str, key: str) -> Setting | None:
        result = await self.db.execute(
            select(Setting).where(Setting.user_id == user_id, Setting.key == key)
        )
        return result.scalar_one_or_none()
