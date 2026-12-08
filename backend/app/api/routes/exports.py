from __future__ import annotations

import os

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.exceptions import NotFoundError, ValidationAppError
from app.db.session import get_db
from app.models.lead import Lead
from app.models.search import Search
from app.models.user import User
from app.repositories.misc_repository import ExportRepository
from app.schemas.export import ExportRead, ExportRequest
from app.services.export_service import export_service

router = APIRouter(prefix="/exports", tags=["Exports"])


@router.post("", response_model=ExportRead, status_code=201)
async def create_export(
    payload: ExportRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    search_result = await db.execute(select(Search).where(Search.id == payload.search_id))
    search = search_result.scalar_one_or_none()
    if not search or search.user_id != user.id:
        raise NotFoundError("Search not found.")

    query = select(Lead).where(Lead.search_id == payload.search_id)
    if payload.lead_ids:
        query = query.where(Lead.id.in_(payload.lead_ids))
    result = await db.execute(query)
    leads = result.scalars().unique().all()

    # ensure lead.scores relationship is loaded for the export columns
    for lead in leads:
        await db.refresh(lead, attribute_names=["scores"])

    if payload.file_type == "csv":
        path, row_count = export_service.export_csv(leads, filename_prefix=f"search_{search.id[:8]}")
    elif payload.file_type == "xlsx":
        path, row_count = export_service.export_xlsx(leads, filename_prefix=f"search_{search.id[:8]}")
    else:
        raise ValidationAppError("file_type must be 'csv' or 'xlsx'.")

    export = await ExportRepository(db).create(
        user_id=user.id,
        search_id=search.id,
        file_type=payload.file_type,
        file_path=path,
        row_count=row_count,
    )
    await db.commit()

    return ExportRead(
        id=export.id,
        search_id=export.search_id,
        file_type=export.file_type,
        row_count=export.row_count,
        created_at=export.created_at,
        download_url=f"/api/v1/exports/{export.id}/download",
    )


@router.get("")
async def list_exports(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    exports = await ExportRepository(db).list_for_user(user.id)
    return [
        ExportRead(
            id=e.id,
            search_id=e.search_id,
            file_type=e.file_type,
            row_count=e.row_count,
            created_at=e.created_at,
            download_url=f"/api/v1/exports/{e.id}/download",
        )
        for e in exports
    ]


@router.get("/{export_id}/download")
async def download_export(export_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    export = await ExportRepository(db).get(export_id)
    if not export or export.user_id != user.id:
        raise NotFoundError("Export not found.")
    if not os.path.exists(export.file_path):
        raise NotFoundError("Export file is no longer available.")
    media_type = (
        "text/csv"
        if export.file_type == "csv"
        else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    return FileResponse(export.file_path, media_type=media_type, filename=os.path.basename(export.file_path))
