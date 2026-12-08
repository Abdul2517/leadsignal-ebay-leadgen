"""Public-data enrichment service.

Given a seller/store name, this tries to find:
  - a public business website
  - a publicly listed contact email
  - a publicly listed phone number
  - a public LinkedIn company page

Rules (see PRD):
  - Only ever reads content that is already public.
  - Respects robots.txt before fetching any third-party page.
  - Never logs in, never bypasses auth, never scrapes gated content.
  - If nothing public is found, the corresponding field stays `None` — it is
    never guessed or fabricated.

This module is intentionally pluggable: `WebSearchProvider` is the only piece
that talks to an external search index. Swap `NullWebSearchProvider` for a
real provider (e.g. Bing Web Search API, SerpAPI, Google Programmable Search)
by setting `enrichment_service.search_provider` at startup.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")
GENERIC_EMAIL_PREFIXES = {"noreply", "no-reply", "donotreply", "example", "test"}


@dataclass
class EnrichmentResult:
    website_url: Optional[str] = None
    public_email: Optional[str] = None
    public_phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    sources: dict[str, str] | None = None
    status: str = "not_found"  # not_found | partial | found


class WebSearchProvider:
    """Abstract interface for a pluggable public web search backend."""

    async def search(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        """Return a list of {"title", "url", "snippet"} for a public web query."""
        raise NotImplementedError


class NullWebSearchProvider(WebSearchProvider):
    """Default no-op provider so the app runs out of the box without a search API key."""

    async def search(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        logger.info("web_search_skipped_no_provider", query=query)
        return []


class SerpApiWebSearchProvider(WebSearchProvider):
    """Public web search backed by SerpAPI (https://serpapi.com).

    Used only to locate a seller's already-public website / LinkedIn company
    page — the same thing a person would do by Googling the store name. No
    private or gated data is ever touched.
    """

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    async def search(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    "https://serpapi.com/search",
                    params={
                        "engine": "google",
                        "q": query,
                        "num": max_results,
                        "api_key": self.api_key,
                    },
                )
            if resp.status_code != 200:
                logger.info("serpapi_error", status=resp.status_code, query=query)
                return []
            data = resp.json()
            results = []
            for item in data.get("organic_results", [])[:max_results]:
                url = item.get("link")
                if not url:
                    continue
                results.append(
                    {
                        "title": item.get("title", ""),
                        "url": url,
                        "snippet": item.get("snippet", ""),
                    }
                )
            return results
        except httpx.HTTPError as exc:
            logger.info("serpapi_request_failed", query=query, error=str(exc))
            return []


class RobotsCache:
    def __init__(self) -> None:
        self._cache: dict[str, RobotFileParser] = {}

    async def is_allowed(self, url: str, user_agent: str = "eBayLeadGenBot") -> bool:
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        parser = self._cache.get(origin)
        if parser is None:
            parser = RobotFileParser()
            parser.set_url(f"{origin}/robots.txt")
            try:
                async with httpx.AsyncClient(timeout=5) as client:
                    resp = await client.get(f"{origin}/robots.txt")
                if resp.status_code == 200:
                    parser.parse(resp.text.splitlines())
                else:
                    parser.parse([])  # no robots.txt => default allow
            except httpx.HTTPError:
                parser.parse([])
            self._cache[origin] = parser
        return parser.can_fetch(user_agent, url)


class EnrichmentService:
    def __init__(self, search_provider: WebSearchProvider | None = None) -> None:
        self.search_provider = search_provider or NullWebSearchProvider()
        self.robots = RobotsCache()

    async def _fetch_public_page(self, url: str) -> Optional[str]:
        if not await self.robots.is_allowed(url):
            logger.info("robots_disallowed", url=url)
            return None
        try:
            async with httpx.AsyncClient(
                timeout=10, follow_redirects=True, headers={"User-Agent": "eBayLeadGenBot/1.0 (+public data only)"}
            ) as client:
                resp = await client.get(url)
            if resp.status_code == 200 and "text/html" in resp.headers.get("content-type", ""):
                return resp.text
        except httpx.HTTPError as exc:
            logger.info("fetch_failed", url=url, error=str(exc))
        return None

    @staticmethod
    def _extract_email(html: str) -> Optional[str]:
        for match in EMAIL_RE.findall(html):
            prefix = match.split("@")[0].lower()
            if not any(prefix.startswith(bad) for bad in GENERIC_EMAIL_PREFIXES):
                return match
        return None

    @staticmethod
    def _extract_phone(html: str) -> Optional[str]:
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(" ")
        match = PHONE_RE.search(text)
        return match.group(0) if match else None

    async def enrich_seller(self, store_name: str, ebay_username: str) -> EnrichmentResult:
        sources: dict[str, str] = {}
        result = EnrichmentResult()

        # 1. Try to find an official business website via public web search
        website_hits = await self.search_provider.search(f'"{store_name}" official website')
        website_url = website_hits[0]["url"] if website_hits else None

        if website_url:
            html = await self._fetch_public_page(website_url)
            if html:
                result.website_url = website_url
                sources["website_url"] = website_url
                email = self._extract_email(html)
                if email:
                    result.public_email = email
                    sources["public_email"] = website_url
                phone = self._extract_phone(html)
                if phone:
                    result.public_phone = phone
                    sources["public_phone"] = website_url

                # Check a public "contact us" page too, if linked
                soup = BeautifulSoup(html, "html.parser")
                contact_link = next(
                    (
                        a["href"]
                        for a in soup.find_all("a", href=True)
                        if "contact" in a["href"].lower() or "contact" in a.get_text("").lower()
                    ),
                    None,
                )
                if contact_link and (not result.public_email or not result.public_phone):
                    contact_url = contact_link if contact_link.startswith("http") else f"{website_url.rstrip('/')}/{contact_link.lstrip('/')}"
                    contact_html = await self._fetch_public_page(contact_url)
                    if contact_html:
                        if not result.public_email:
                            email = self._extract_email(contact_html)
                            if email:
                                result.public_email = email
                                sources["public_email"] = contact_url
                        if not result.public_phone:
                            phone = self._extract_phone(contact_html)
                            if phone:
                                result.public_phone = phone
                                sources["public_phone"] = contact_url

        # 2. Try to find a public LinkedIn company page
        linkedin_hits = await self.search_provider.search(f'"{store_name}" site:linkedin.com/company')
        for hit in linkedin_hits:
            if "linkedin.com/company" in hit["url"]:
                result.linkedin_url = hit["url"]
                sources["linkedin_url"] = hit["url"]
                break

        result.sources = sources or None
        found_count = sum(
            1
            for v in [result.website_url, result.public_email, result.public_phone, result.linkedin_url]
            if v
        )
        result.status = "found" if found_count >= 2 else ("partial" if found_count == 1 else "not_found")
        return result


def _default_search_provider() -> WebSearchProvider:
    if settings.SERPAPI_KEY:
        return SerpApiWebSearchProvider(settings.SERPAPI_KEY)
    return NullWebSearchProvider()


enrichment_service = EnrichmentService(search_provider=_default_search_provider())
