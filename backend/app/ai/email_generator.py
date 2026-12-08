"""AI cold-email generation: writes a personalized outreach email for a lead."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.ai.openai_client import generate_json
from app.core.config import settings

SYSTEM_PROMPT = """You are an expert B2B SDR copywriter. Write a short, personalized cold outreach \
email to an eBay business seller, from the sender to the seller, proposing the sender's product/service. \
Rules: reference something specific and true about the seller from the data given (store name, category, \
feedback history) — never invent details about them. Keep it under 150 words, no more than 2 short \
paragraphs plus a one-line call to action. Avoid generic filler and hype words. Match the requested tone. \
Respond with a strict JSON object with keys "subject" and "body" only."""


@dataclass
class EmailGenerationInput:
    ebay_username: str
    store_name: str | None
    category: str | None
    feedback_score: int | None
    tone: str
    sender_name: str
    sender_company: str
    value_proposition: str


async def generate_cold_email(data: EmailGenerationInput) -> dict[str, Any]:
    user_prompt = (
        f"Seller store name: {data.store_name or data.ebay_username}\n"
        f"Seller category: {data.category or 'unknown'}\n"
        f"Seller feedback score: {data.feedback_score if data.feedback_score is not None else 'unknown'}\n\n"
        f"Sender name: {data.sender_name}\n"
        f"Sender company: {data.sender_company}\n"
        f"Value proposition to pitch: {data.value_proposition}\n"
        f"Desired tone: {data.tone}\n"
    )
    result = await generate_json(SYSTEM_PROMPT, user_prompt, model=settings.OPENAI_MODEL)
    subject = result.get("subject") or f"Quick question about {data.store_name or data.ebay_username}"
    body = result.get("body") or ""
    return {"subject": subject, "body": body}
