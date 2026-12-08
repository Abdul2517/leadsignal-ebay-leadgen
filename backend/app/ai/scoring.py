"""AI lead scoring: rates a discovered seller as a cold-outreach lead 0-100."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.ai.openai_client import generate_json
from app.core.config import settings

SYSTEM_PROMPT = """You are a B2B lead-qualification analyst for an outreach team that contacts \
eBay business sellers. You score how promising a lead is for a cold outreach campaign, based only \
on the seller data provided. Respond with a strict JSON object with keys: \
"score" (integer 0-100), "grade" (one of "A","B","C","D","F"), "reasoning" (2-4 sentences explaining \
the score), and "signals" (an object of short key facts you weighed, e.g. "feedback_volume", \
"has_public_contact", "storefront_maturity"). Never invent facts not present in the input. If a field \
is missing/null, treat it as unknown rather than negative."""


@dataclass
class ScoringInput:
    ebay_username: str
    store_name: str | None
    category: str | None
    feedback_score: int | None
    positive_feedback_percent: float | None
    location: str | None
    has_website: bool
    has_public_email: bool
    has_public_phone: bool
    has_linkedin: bool


async def score_lead(data: ScoringInput) -> dict[str, Any]:
    user_prompt = (
        "Score this eBay business seller as a cold-outreach lead.\n\n"
        f"eBay username: {data.ebay_username}\n"
        f"Store name: {data.store_name or 'unknown'}\n"
        f"Category: {data.category or 'unknown'}\n"
        f"Feedback score: {data.feedback_score if data.feedback_score is not None else 'unknown'}\n"
        f"Positive feedback %: {data.positive_feedback_percent if data.positive_feedback_percent is not None else 'unknown'}\n"
        f"Location: {data.location or 'unknown'}\n"
        f"Has public website: {data.has_website}\n"
        f"Has public email: {data.has_public_email}\n"
        f"Has public phone: {data.has_public_phone}\n"
        f"Has LinkedIn company page: {data.has_linkedin}\n"
    )
    result = await generate_json(SYSTEM_PROMPT, user_prompt, model=settings.OPENAI_MODEL)

    score = int(result.get("score", 0))
    score = max(0, min(100, score))
    grade = result.get("grade") or _grade_from_score(score)
    reasoning = result.get("reasoning") or "No reasoning provided."
    signals = result.get("signals") or {}
    return {"score": score, "grade": grade, "reasoning": reasoning, "signals": signals}


def _grade_from_score(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"
