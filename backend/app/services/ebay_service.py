"""Discovers public eBay business sellers from keyword searches.

Only uses eBay's official Browse API (public read-only data). We identify
"business" sellers heuristically as accounts with a storefront and a
meaningful feedback history — never anything from a private/authenticated
endpoint.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from app.services.ebay_client import ebay_client


@dataclass
class DiscoveredSeller:
    ebay_username: str
    store_name: Optional[str] = None
    ebay_store_url: Optional[str] = None
    category: Optional[str] = None
    feedback_score: Optional[int] = None
    positive_feedback_percent: Optional[float] = None
    location: Optional[str] = None
    raw_ebay_data: dict[str, Any] = field(default_factory=dict)


class EbaySellerDiscoveryService:
    MIN_FEEDBACK_SCORE_FOR_BUSINESS = 50

    async def discover_sellers(
        self,
        query: str,
        category_id: str | None = None,
        min_feedback_score: int | None = None,
        location: str | None = None,
        limit: int = 50,
    ) -> list[DiscoveredSeller]:
        threshold = min_feedback_score or self.MIN_FEEDBACK_SCORE_FOR_BUSINESS
        sellers_by_username: dict[str, DiscoveredSeller] = {}

        offset = 0
        page_size = 50
        fetched_items = 0
        max_items_to_scan = max(limit * 4, 200)  # scan enough items to find `limit` distinct sellers

        while fetched_items < max_items_to_scan and len(sellers_by_username) < limit:
            page = await ebay_client.search_items(
                query=query, category_id=category_id, limit=page_size, offset=offset
            )
            items = page.get("itemSummaries", [])
            if not items:
                break

            for item in items:
                seller = item.get("seller", {})
                username = seller.get("username")
                if not username or username in sellers_by_username:
                    continue

                feedback_score = seller.get("feedbackScore")
                feedback_pct = seller.get("feedbackPercentage")
                feedback_pct = float(feedback_pct) if feedback_pct is not None else None

                if feedback_score is not None and feedback_score < threshold:
                    continue

                item_location = item.get("itemLocation", {})
                seller_location = ", ".join(
                    filter(None, [item_location.get("city"), item_location.get("country")])
                ) or None
                if location and seller_location and location.lower() not in seller_location.lower():
                    continue

                store_url = f"https://www.ebay.com/usr/{username}"
                category_name = None
                categories = item.get("categories") or []
                if categories:
                    category_name = categories[0].get("categoryName")

                sellers_by_username[username] = DiscoveredSeller(
                    ebay_username=username,
                    store_name=seller.get("storeName") or username,
                    ebay_store_url=store_url,
                    category=category_name,
                    feedback_score=feedback_score,
                    positive_feedback_percent=feedback_pct,
                    location=seller_location,
                    raw_ebay_data={"sample_item": item.get("itemId"), "title": item.get("title")},
                )

                if len(sellers_by_username) >= limit:
                    break

            fetched_items += len(items)
            offset += page_size
            if page.get("total", 0) <= offset:
                break

        return list(sellers_by_username.values())


ebay_seller_discovery_service = EbaySellerDiscoveryService()
