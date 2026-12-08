from __future__ import annotations

import pytest

from app.services.enrichment_service import EnrichmentService

pytestmark = pytest.mark.asyncio


def test_extract_email_skips_generic_addresses():
    html = "<p>Contact us at noreply@example.com or sales@widgetworld.com</p>"
    email = EnrichmentService._extract_email(html)
    assert email == "sales@widgetworld.com"


def test_extract_email_returns_none_when_absent():
    assert EnrichmentService._extract_email("<p>No contact info here.</p>") is None


def test_extract_phone_finds_us_format():
    html = "<p>Call us: (614) 555-0182 for support.</p>"
    phone = EnrichmentService._extract_phone(html)
    assert phone is not None
    assert "555" in phone


async def test_robots_disallow_blocks_fetch(monkeypatch):
    service = EnrichmentService()

    async def fake_is_allowed(url, user_agent="eBayLeadGenBot"):
        return False

    monkeypatch.setattr(service.robots, "is_allowed", fake_is_allowed)
    result = await service._fetch_public_page("https://example.com/private")
    assert result is None
