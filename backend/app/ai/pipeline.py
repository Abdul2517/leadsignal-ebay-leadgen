"""LangGraph pipeline: enrich a discovered seller's public data, then score the lead.

Using a graph (rather than calling each step imperatively) makes the pipeline
easy to extend — e.g. adding a conditional "needs human review" branch — and
gives each step isolated, typed state and retry behavior.
"""
from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.ai.scoring import ScoringInput, score_lead
from app.services.enrichment_service import enrichment_service


class LeadPipelineState(TypedDict, total=False):
    ebay_username: str
    store_name: str | None
    category: str | None
    feedback_score: int | None
    positive_feedback_percent: float | None
    location: str | None
    enrichment: dict[str, Any]
    scoring: dict[str, Any]


async def _enrich_node(state: LeadPipelineState) -> LeadPipelineState:
    result = await enrichment_service.enrich_seller(
        store_name=state.get("store_name") or state["ebay_username"],
        ebay_username=state["ebay_username"],
    )
    state["enrichment"] = {
        "website_url": result.website_url,
        "public_email": result.public_email,
        "public_phone": result.public_phone,
        "linkedin_url": result.linkedin_url,
        "status": result.status,
        "sources": result.sources,
    }
    return state


async def _score_node(state: LeadPipelineState) -> LeadPipelineState:
    enrichment = state.get("enrichment", {})
    scoring_result = await score_lead(
        ScoringInput(
            ebay_username=state["ebay_username"],
            store_name=state.get("store_name"),
            category=state.get("category"),
            feedback_score=state.get("feedback_score"),
            positive_feedback_percent=state.get("positive_feedback_percent"),
            location=state.get("location"),
            has_website=bool(enrichment.get("website_url")),
            has_public_email=bool(enrichment.get("public_email")),
            has_public_phone=bool(enrichment.get("public_phone")),
            has_linkedin=bool(enrichment.get("linkedin_url")),
        )
    )
    state["scoring"] = scoring_result
    return state


def build_lead_pipeline():
    graph = StateGraph(LeadPipelineState)
    graph.add_node("enrich", _enrich_node)
    graph.add_node("score", _score_node)
    graph.set_entry_point("enrich")
    graph.add_edge("enrich", "score")
    graph.add_edge("score", END)
    return graph.compile()


_pipeline = None


def get_lead_pipeline():
    global _pipeline
    if _pipeline is None:
        _pipeline = build_lead_pipeline()
    return _pipeline


async def run_lead_pipeline(
    ebay_username: str,
    store_name: str | None,
    category: str | None,
    feedback_score: int | None,
    positive_feedback_percent: float | None,
    location: str | None,
) -> LeadPipelineState:
    pipeline = get_lead_pipeline()
    initial_state: LeadPipelineState = {
        "ebay_username": ebay_username,
        "store_name": store_name,
        "category": category,
        "feedback_score": feedback_score,
        "positive_feedback_percent": positive_feedback_percent,
        "location": location,
    }
    return await pipeline.ainvoke(initial_state)
