from __future__ import annotations

from sqlalchemy import and_, asc, desc, func, or_, select
from sqlalchemy.orm import selectinload

from app.models.lead import EmailDraft, Lead, LeadScore
from app.repositories.base import BaseRepository
from app.schemas.lead import LeadFilterParams


class LeadRepository(BaseRepository[Lead]):
    model = Lead

    async def get_with_relations(self, lead_id: str) -> Lead | None:
        result = await self.db.execute(
            select(Lead)
            .options(selectinload(Lead.scores), selectinload(Lead.email_drafts))
            .where(Lead.id == lead_id)
        )
        return result.scalar_one_or_none()

    async def filter_leads(self, user_id: str, params: LeadFilterParams):
        # Join to Search to scope leads to the requesting user's own searches
        from app.models.search import Search

        conditions = [Search.user_id == user_id]

        if params.search_id:
            conditions.append(Lead.search_id == params.search_id)
        if params.has_email is True:
            conditions.append(Lead.public_email.is_not(None))
        elif params.has_email is False:
            conditions.append(Lead.public_email.is_(None))
        if params.has_phone is True:
            conditions.append(Lead.public_phone.is_not(None))
        elif params.has_phone is False:
            conditions.append(Lead.public_phone.is_(None))
        if params.has_website is True:
            conditions.append(Lead.website_url.is_not(None))
        elif params.has_website is False:
            conditions.append(Lead.website_url.is_(None))
        if params.category:
            conditions.append(Lead.category.ilike(f"%{params.category}%"))
        if params.query:
            like = f"%{params.query}%"
            conditions.append(
                or_(Lead.ebay_username.ilike(like), Lead.store_name.ilike(like))
            )

        base_query = (
            select(Lead)
            .options(selectinload(Lead.scores))
            .join(Search, Lead.search_id == Search.id)
            .where(and_(*conditions))
        )
        count_query = select(func.count()).select_from(Lead).join(Search, Lead.search_id == Search.id).where(
            and_(*conditions)
        )

        if params.sort_by == "score":
            # sort by best (latest) lead score, nulls last
            base_query = (
                base_query.outerjoin(LeadScore, LeadScore.lead_id == Lead.id)
                .group_by(Lead.id)
                .order_by(
                    (desc if params.sort_order == "desc" else asc)(func.max(LeadScore.score))
                )
            )
        else:
            sort_column = getattr(Lead, params.sort_by, Lead.created_at)
            order_fn = desc if params.sort_order == "desc" else asc
            base_query = base_query.order_by(order_fn(sort_column))

        offset = (params.page - 1) * params.page_size
        base_query = base_query.offset(offset).limit(params.page_size)

        result = await self.db.execute(base_query)
        total = (await self.db.execute(count_query)).scalar_one()
        return result.scalars().unique().all(), total


class LeadScoreRepository(BaseRepository[LeadScore]):
    model = LeadScore


class EmailDraftRepository(BaseRepository[EmailDraft]):
    model = EmailDraft
