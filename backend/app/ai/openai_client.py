"""Thin wrapper around the OpenAI Responses API with structured JSON output."""
from __future__ import annotations

import json
from typing import Any

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)

_client: AsyncOpenAI | None = None


def get_openai_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        if not settings.OPENAI_API_KEY:
            raise ExternalServiceError(
                "OPENAI_API_KEY is not configured. Set it in your environment to enable AI features."
            )
        _client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    return _client


@retry(reraise=True, stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
async def generate_json(system_prompt: str, user_prompt: str, model: str | None = None) -> dict[str, Any]:
    """Calls the OpenAI Chat Completions API and parses a strict-JSON reply."""
    client = get_openai_client()
    response = await client.chat.completions.create(
        model=model or settings.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
    )
    raw_text = response.choices[0].message.content or ""
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError as exc:
        logger.error("openai_invalid_json", raw=raw_text[:500])
        raise ExternalServiceError("The AI model returned an invalid response.") from exc
