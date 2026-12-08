"""Thin async client around eBay's official Browse API (developer.ebay.com).

Uses the OAuth2 client-credentials grant, which only grants access to
*public* read-only endpoints (item search, item details) — no user data,
no ability to bypass authentication anywhere on eBay.
"""
from __future__ import annotations

import base64
import time
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)


class EbayClient:
    def __init__(self) -> None:
        self._token: str | None = None
        self._token_expires_at: float = 0.0

    async def _fetch_token(self) -> str:
        if not settings.EBAY_CLIENT_ID or not settings.EBAY_CLIENT_SECRET:
            raise ExternalServiceError(
                "eBay API credentials are not configured. Set EBAY_CLIENT_ID / "
                "EBAY_CLIENT_SECRET in your environment (see developer.ebay.com)."
            )

        credentials = base64.b64encode(
            f"{settings.EBAY_CLIENT_ID}:{settings.EBAY_CLIENT_SECRET}".encode()
        ).decode()

        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                f"{settings.ebay_base_url}/identity/v1/oauth2/token",
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Authorization": f"Basic {credentials}",
                },
                data={
                    "grant_type": "client_credentials",
                    "scope": "https://api.ebay.com/oauth/api_scope",
                },
            )
        if response.status_code != 200:
            raise ExternalServiceError(
                "Failed to authenticate with the eBay API.", status=response.status_code, body=response.text
            )
        payload = response.json()
        self._token = payload["access_token"]
        self._token_expires_at = time.monotonic() + payload.get("expires_in", 7200) - 60
        return self._token

    async def _get_token(self) -> str:
        if self._token and time.monotonic() < self._token_expires_at:
            return self._token
        return await self._fetch_token()

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.5, min=0.5, max=4),
        retry=retry_if_exception_type(httpx.TransportError),
    )
    async def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        token = await self._get_token()
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(
                f"{settings.ebay_base_url}{path}",
                headers={
                    "Authorization": f"Bearer {token}",
                    "X-EBAY-C-MARKETPLACE-ID": settings.EBAY_MARKETPLACE_ID,
                    "Content-Type": "application/json",
                },
                params=params,
            )
        if response.status_code == 401:
            # token may have been revoked/expired early — force refresh once
            self._token = None
            token = await self._get_token()
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.get(
                    f"{settings.ebay_base_url}{path}",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "X-EBAY-C-MARKETPLACE-ID": settings.EBAY_MARKETPLACE_ID,
                    },
                    params=params,
                )
        if response.status_code >= 400:
            logger.warning("ebay_api_error", path=path, status=response.status_code, body=response.text[:500])
            raise ExternalServiceError(
                "The eBay API returned an error.", status=response.status_code
            )
        return response.json()

    async def search_items(
        self, query: str, category_id: str | None = None, limit: int = 50, offset: int = 0
    ) -> dict[str, Any]:
        """GET /buy/browse/v1/item_summary/search — public item search."""
        params: dict[str, Any] = {"q": query, "limit": min(limit, 200), "offset": offset}
        if category_id:
            params["category_ids"] = category_id
        return await self._get("/buy/browse/v1/item_summary/search", params)

    async def get_item(self, item_id: str) -> dict[str, Any]:
        """GET /buy/browse/v1/item/{item_id} — public item detail (includes seller info)."""
        return await self._get(f"/buy/browse/v1/item/{item_id}", {})


ebay_client = EbayClient()
