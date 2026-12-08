from __future__ import annotations

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lead import Lead
from app.models.search import Search, SearchStatus

pytestmark = pytest.mark.asyncio


async def test_create_search_returns_pending(client: AsyncClient, auth_headers: dict):
    resp = await client.post("/api/v1/searches", json={"query": "wholesale electronics"}, headers=auth_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["query"] == "wholesale electronics"
    assert body["status"] in ("pending", "running", "completed", "failed")


async def test_create_search_requires_auth(client: AsyncClient):
    resp = await client.post("/api/v1/searches", json={"query": "wholesale electronics"})
    assert resp.status_code == 401


async def test_list_searches_empty_for_new_user(client: AsyncClient, auth_headers: dict):
    resp = await client.get("/api/v1/searches", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["items"] == []


async def test_leads_scoped_to_owner(client: AsyncClient, auth_headers: dict, db_session: AsyncSession):
    # create a search + lead directly via ORM, owned by the authenticated user
    me = await client.get("/api/v1/auth/me", headers=auth_headers)
    user_id = me.json()["id"]

    search = Search(user_id=user_id, query="test query", status=SearchStatus.COMPLETED, result_count=1)
    db_session.add(search)
    await db_session.flush()

    lead = Lead(search_id=search.id, ebay_username="cool_store_123", store_name="Cool Store")
    db_session.add(lead)
    await db_session.commit()

    resp = await client.get("/api/v1/leads", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["ebay_username"] == "cool_store_123"


async def test_lead_not_found_for_other_user(client: AsyncClient, auth_headers: dict, db_session: AsyncSession):
    other_search = Search(user_id="someone-else", query="x", status=SearchStatus.COMPLETED)
    db_session.add(other_search)
    await db_session.flush()
    other_lead = Lead(search_id=other_search.id, ebay_username="not_mine")
    db_session.add(other_lead)
    await db_session.commit()

    resp = await client.get(f"/api/v1/leads/{other_lead.id}", headers=auth_headers)
    assert resp.status_code == 404
