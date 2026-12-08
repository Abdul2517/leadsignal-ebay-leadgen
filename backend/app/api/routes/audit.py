from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.user import User
from app.repositories.misc_repository import AuditLogRepository
from app.schemas.audit import AuditLogRead

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("", response_model=list[AuditLogRead])
async def list_audit_logs(admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    repo = AuditLogRepository(db)
    return await repo.list_recent(limit=200)
