from __future__ import annotations

import math
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.email_generator import EmailGenerationInput, generate_cold_email
from app.ai.scoring import ScoringInput, score_lead
from app.api.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models.user import User
from app.repositories.lead_repository import EmailDraftRepository, LeadRepository, LeadScoreRepository
from app.schemas.lead import (
    EmailDraftRead,
    EmailDraftRequest,
    LeadFilterParams,
    LeadRead,
    LeadScoreRead,
)

router = APIRouter(prefix="/leads", tags=["Leads"])


async def _get_owned_lead(lead_id: str, user: User, db: AsyncSession):
    repo = LeadRepository(db)
    lead = await repo.get_with_relations(lead_id)
    if not lead or lead.search.user_id != user.id:
        raise NotFoundError("Lead not found.")
    return lead


@router.get("")
async def list_leads(
    search_id: Optional[str] = Query(default=None),
    min_score: Optional[int] = Query(default=None, ge=0, le=100),
    has_email: Optional[bool] = Query(default=None),
    has_phone: Optional[bool] = Query(default=None),
    has_website: Optional[bool] = Query(default=None),
    category: Optional[str] = Query(default=None),
    query: Optional[str] = Query(default=None),
    sort_by: str = Query(default="created_at", pattern="^(created_at|feedback_score|score|store_name)$"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    params = LeadFilterParams(
        search_id=search_id,
        min_score=min_score,
        has_email=has_email,
        has_phone=has_phone,
        has_website=has_website,
        category=category,
        query=query,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    repo = LeadRepository(db)
    items, total = await repo.filter_leads(user.id, params)
    for lead in items:
        lead.latest_score = max(lead.scores, key=lambda s: s.created_at) if lead.scores else None
    return {
        "items": [LeadRead.model_validate(i) for i in items],
        "total": total,
        "page": params.page,
        "page_size": params.page_size,
        "total_pages": max(1, math.ceil(total / params.page_size)),
    }


@router.get("/{lead_id}", response_model=LeadRead)
async def get_lead(lead_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    lead = await _get_owned_lead(lead_id, user, db)
    lead.latest_score = max(lead.scores, key=lambda s: s.created_at) if lead.scores else None
    return lead


@router.get("/{lead_id}/scores")
async def get_lead_scores(lead_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    lead = await _get_owned_lead(lead_id, user, db)
    return [LeadScoreRead.model_validate(s) for s in sorted(lead.scores, key=lambda s: s.created_at, reverse=True)]


@router.post("/{lead_id}/score", response_model=LeadScoreRead, status_code=201)
async def rescore_lead(lead_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    lead = await _get_owned_lead(lead_id, user, db)
    result = await score_lead(
        ScoringInput(
            ebay_username=lead.ebay_username,
            store_name=lead.store_name,
            category=lead.category,
            feedback_score=lead.feedback_score,
            positive_feedback_percent=lead.positive_feedback_percent,
            location=lead.location,
            has_website=bool(lead.website_url),
            has_public_email=bool(lead.public_email),
            has_public_phone=bool(lead.public_phone),
            has_linkedin=bool(lead.linkedin_url),
        )
    )
    score = await LeadScoreRepository(db).create(
        lead_id=lead.id,
        score=result["score"],
        grade=result["grade"],
        reasoning=result["reasoning"],
        signals=result.get("signals"),
        model_used="openai",
    )
    await db.commit()
    return score


@router.get("/{lead_id}/emails")
async def get_lead_emails(lead_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    lead = await _get_owned_lead(lead_id, user, db)
    return [
        EmailDraftRead.model_validate(e)
        for e in sorted(lead.email_drafts, key=lambda e: e.created_at, reverse=True)
    ]


@router.post("/{lead_id}/emails", response_model=EmailDraftRead, status_code=201)
async def generate_email(
    lead_id: str,
    payload: EmailDraftRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    lead = await _get_owned_lead(lead_id, user, db)
    result = await generate_cold_email(
        EmailGenerationInput(
            ebay_username=lead.ebay_username,
            store_name=lead.store_name,
            category=lead.category,
            feedback_score=lead.feedback_score,
            tone=payload.tone,
            sender_name=payload.sender_name,
            sender_company=payload.sender_company,
            value_proposition=payload.value_proposition,
        )
    )
    draft = await EmailDraftRepository(db).create(
        lead_id=lead.id,
        subject=result["subject"],
        body=result["body"],
        tone=payload.tone,
        model_used="openai",
    )
    await db.commit()
    return draft