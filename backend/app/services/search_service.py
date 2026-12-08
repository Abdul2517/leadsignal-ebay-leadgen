from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ai.scoring import ScoringInput, score_lead
from app.core.logging import get_logger
from app.db.session import AsyncSessionLocal
from app.models.search import SearchStatus
from app.repositories.lead_repository import LeadRepository, LeadScoreRepository
from app.repositories.search_repository import SearchHistoryRepository, SearchRepository
from app.schemas.search import SearchCreate
from app.services.ebay_service import ebay_seller_discovery_service
from app.services.enrichment_service import enrichment_service

logger = get_logger(__name__)


class SearchService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.searches = SearchRepository(db)
        self.history = SearchHistoryRepository(db)

    async def create_search(self, user_id: str, payload: SearchCreate):
        search = await self.searches.create(
            user_id=user_id,
            query=payload.query,
            category_id=payload.category_id,
            filters={
                "min_feedback_score": payload.min_feedback_score,
                "location": payload.location,
                "limit": payload.limit,
            },
            status=SearchStatus.PENDING,
        )
        return search

    async def run_search(self, search_id: str) -> None:
        """Executed as a background task with its own DB session/lifecycle."""
        async with AsyncSessionLocal() as db:
            searches = SearchRepository(db)
            leads_repo = LeadRepository(db)
            scores_repo = LeadScoreRepository(db)
            history_repo = SearchHistoryRepository(db)

            search = await searches.get(search_id)
            if not search:
                return
            search.status = SearchStatus.RUNNING
            await db.flush()
            await db.commit()

            try:
                filters = search.filters or {}
                sellers = await ebay_seller_discovery_service.discover_sellers(
                    query=search.query,
                    category_id=search.category_id,
                    min_feedback_score=filters.get("min_feedback_score"),
                    location=filters.get("location"),
                    limit=filters.get("limit", 50),
                )

                for seller in sellers:
                    lead = await leads_repo.create(
                        search_id=search.id,
                        ebay_username=seller.ebay_username,
                        store_name=seller.store_name,
                        ebay_store_url=seller.ebay_store_url,
                        category=seller.category,
                        feedback_score=seller.feedback_score,
                        positive_feedback_percent=seller.positive_feedback_percent,
                        location=seller.location,
                        raw_ebay_data=seller.raw_ebay_data,
                        enrichment_status="pending",
                    )

                    # --- Enrichment: saved on its own, independent of scoring ---
                    try:
                        enrichment = await enrichment_service.enrich_seller(
                            store_name=seller.store_name or seller.ebay_username,
                            ebay_username=seller.ebay_username,
                        )
                        await leads_repo.update(
                            lead,
                            website_url=enrichment.website_url,
                            public_email=enrichment.public_email,
                            public_phone=enrichment.public_phone,
                            linkedin_url=enrichment.linkedin_url,
                            enrichment_status=enrichment.status,
                            enrichment_sources=enrichment.sources,
                        )
                    except Exception as exc:  # noqa: BLE001 — isolate per-lead failures
                        logger.warning("enrichment_failed", lead_id=lead.id, error=str(exc))
                        await leads_repo.update(lead, enrichment_status="not_found")

                    # --- AI scoring: separate try/except so it never discards enrichment ---
                    try:
                        scoring = await score_lead(
                            ScoringInput(
                                ebay_username=seller.ebay_username,
                                store_name=seller.store_name,
                                category=seller.category,
                                feedback_score=seller.feedback_score,
                                positive_feedback_percent=seller.positive_feedback_percent,
                                location=seller.location,
                                has_website=bool(lead.website_url),
                                has_public_email=bool(lead.public_email),
                                has_public_phone=bool(lead.public_phone),
                                has_linkedin=bool(lead.linkedin_url),
                            )
                        )
                        await scores_repo.create(
                            lead_id=lead.id,
                            score=scoring["score"],
                            grade=scoring["grade"],
                            reasoning=scoring["reasoning"],
                            signals=scoring.get("signals"),
                            model_used="openai",
                        )
                    except Exception as exc:  # noqa: BLE001 — isolate per-lead failures
                        logger.warning("scoring_failed", lead_id=lead.id, error=str(exc))

                search.status = SearchStatus.COMPLETED
                search.result_count = len(sellers)
                await history_repo.create(
                    search_id=search.id,
                    user_id=search.user_id,
                    query_snapshot=search.query,
                    result_count=len(sellers),
                )
            except Exception as exc:  # noqa: BLE001
                logger.error("search_failed", search_id=search_id, error=str(exc))
                search.status = SearchStatus.FAILED
                search.error_message = str(exc)[:1000]

            await db.commit()
