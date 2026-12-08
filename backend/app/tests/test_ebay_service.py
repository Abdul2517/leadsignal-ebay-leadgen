from __future__ import annotations

import pytest

from app.services.ebay_service import EbaySellerDiscoveryService

pytestmark = pytest.mark.asyncio


@pytest.fixture
def sample_ebay_page():
    return {
        "total": 2,
        "itemSummaries": [
            {
                "itemId": "v1|1|0",
                "title": "Bulk lot of widgets",
                "seller": {"username": "widgetworld_biz", "feedbackScore": 5200, "feedbackPercentage": "99.2"},
                "itemLocation": {"city": "Columbus", "country": "US"},
                "categories": [{"categoryName": "Business & Industrial"}],
            },
            {
                "itemId": "v1|2|0",
                "title": "Single used widget",
                "seller": {"username": "casual_seller_99", "feedbackScore": 3, "feedbackPercentage": "100.0"},
                "itemLocation": {"city": "Reno", "country": "US"},
                "categories": [{"categoryName": "Business & Industrial"}],
            },
        ],
    }


async def test_discover_sellers_filters_low_feedback(monkeypatch, sample_ebay_page):
    service = EbaySellerDiscoveryService()

    async def fake_search_items(**kwargs):
        return sample_ebay_page

    monkeypatch.setattr("app.services.ebay_service.ebay_client.search_items", fake_search_items)

    sellers = await service.discover_sellers(query="widgets", limit=10)

    # only the high-feedback business seller should pass the default threshold
    assert len(sellers) == 1
    assert sellers[0].ebay_username == "widgetworld_biz"
    assert sellers[0].ebay_store_url == "https://www.ebay.com/usr/widgetworld_biz"


async def test_discover_sellers_deduplicates_by_username(monkeypatch):
    service = EbaySellerDiscoveryService()
    page = {
        "total": 2,
        "itemSummaries": [
            {
                "itemId": "v1|1|0",
                "seller": {"username": "same_seller", "feedbackScore": 1000, "feedbackPercentage": "99"},
                "itemLocation": {},
                "categories": [],
            },
            {
                "itemId": "v1|2|0",
                "seller": {"username": "same_seller", "feedbackScore": 1000, "feedbackPercentage": "99"},
                "itemLocation": {},
                "categories": [],
            },
        ],
    }

    async def fake_search_items(**kwargs):
        return page

    monkeypatch.setattr("app.services.ebay_service.ebay_client.search_items", fake_search_items)
    sellers = await service.discover_sellers(query="widgets", limit=10)
    assert len(sellers) == 1
