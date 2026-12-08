# LeadSignal — AI eBay Business Lead Generation Platform

An AI-assisted lead-generation platform for **public eBay business sellers**. It discovers sellers
through eBay's official Browse API, enriches them with publicly available contact data, scores each
lead with AI, and drafts personalized cold outreach emails — all from a modern SaaS dashboard.

> **Compliance note:** This project intentionally does **not** scrape ebay.com directly. eBay's Terms
> of Service prohibit automated scraping/bots. Seller discovery instead uses eBay's official
> **Browse API** (OAuth2 client-credentials grant against public read-only endpoints). Website/email/
> phone/LinkedIn enrichment only ever reads pages that are already public, respects `robots.txt`
> before every fetch, and never fabricates a contact detail — missing data is returned as `null`.

---

## Architecture

```
ebay-leadgen/
├── backend/                 FastAPI (Python 3.13), Clean Architecture
│   ├── app/
│   │   ├── api/routes/       REST endpoints (auth, users, searches, leads, exports, audit, settings)
│   │   ├── ai/                OpenAI scoring + email generation + LangGraph orchestration pipeline
│   │   ├── core/              config, security (JWT), logging, exceptions, rate limiting
│   │   ├── db/                async SQLAlchemy engine/session, seed script
│   │   ├── models/             SQLAlchemy ORM models (Users, Searches, Leads, LeadScores, ...)
│   │   ├── repositories/       repository-pattern data access layer
│   │   ├── schemas/            Pydantic request/response DTOs
│   │   ├── services/           eBay client, seller discovery, enrichment, export, auth, search orchestration
│   │   └── tests/               pytest suite (auth, leads, eBay discovery, enrichment, security)
│   └── alembic/                 database migrations
├── frontend/                 Next.js 15 + React 19 + TypeScript + Tailwind dashboard
│   └── src/
│       ├── app/                pages: login, register, dashboard, searches, leads, exports, settings, history
│       ├── components/          UI primitives, layout shell, lead score-ring
│       ├── hooks/                React Query data hooks
│       └── lib/                  Axios client w/ auto token refresh, auth context
├── docker/                    Dockerfiles + nginx reverse proxy config
├── docker-compose.yml
└── .github/workflows/ci.yml   backend + frontend + Docker build CI
```

### Key design choices
- **Repository pattern + service layer** keep route handlers thin; business logic lives in `services/`.
- **DTOs everywhere**: Pydantic schemas at the API boundary, SQLAlchemy models never leak into responses.
- **JWT auth** with short-lived access tokens + rotating, revocable refresh tokens (`sessions` table).
- **LangGraph pipeline** (`app/ai/pipeline.py`) chains enrichment → AI scoring per lead, so it's easy to
  extend (e.g. add a "needs human review" branch) without rewriting the orchestration.
- **Background tasks**: a search runs asynchronously (FastAPI `BackgroundTasks`); the UI polls status.
  Swap in Celery + Redis for horizontal scaling by wiring `USE_CELERY=true` (broker config is already present).
- **Pluggable enrichment**: `WebSearchProvider` is an abstract interface. Ships with a no-op default so
  the app runs without extra API keys; plug in Bing Web Search API / SerpAPI / Google Programmable
  Search to enable live website/LinkedIn discovery.

---

## Running locally (no Docker)

### Prerequisites
- Python 3.13, Node.js 22, PostgreSQL 16 (or use SQLite for a zero-install dev loop)
- An eBay Developer account (developer.ebay.com) for `EBAY_CLIENT_ID` / `EBAY_CLIENT_SECRET`
- An OpenAI API key for AI scoring/email generation

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env — at minimum set SECRET_KEY, EBAY_CLIENT_ID/SECRET, OPENAI_API_KEY.
# For a zero-install DB, set: DATABASE_URL=sqlite+aiosqlite:///./leadgen.db

alembic upgrade head
python -m app.db.seed            # creates admin@example.com / ChangeMe123!
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/api/v1/docs

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env.local       # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

App: http://localhost:3000

### 3. Tests

```bash
cd backend && pytest --cov=app
cd frontend && npm run test
```

---

## Running with Docker

```bash
cp backend/.env.example backend/.env
# edit backend/.env with real EBAY_CLIENT_ID/SECRET and OPENAI_API_KEY

docker compose up --build
```

- App via nginx: http://localhost
- Frontend direct: http://localhost:3000
- Backend direct: http://localhost:8000/api/v1/docs
- Postgres: localhost:5432 (user/pass/db: `leadgen`)

The backend container runs `alembic upgrade head` and seeds a default admin user on startup.

---

## Default credentials (seeded)

```
Email:    admin@example.com
Password: ChangeMe123!
```

**Change this password immediately** via Settings after first login (`/api/v1/auth/change-password`).

---

## Environment variables

See `backend/.env.example` and `frontend/.env.example` for the full, commented list. The essentials:

| Variable | Where | Purpose |
|---|---|---|
| `SECRET_KEY` | backend | JWT signing key — set to a long random string in production |
| `DATABASE_URL` | backend | `postgresql+asyncpg://...` or `sqlite+aiosqlite:///./leadgen.db` |
| `EBAY_CLIENT_ID` / `EBAY_CLIENT_SECRET` | backend | eBay Developer Program app keys (developer.ebay.com) |
| `OPENAI_API_KEY` | backend | Enables AI lead scoring + cold email generation |
| `NEXT_PUBLIC_API_URL` | frontend | Base URL of the backend API |

---

## Feature checklist

✅ JWT authentication (access + rotating refresh tokens, session revocation, admin role)
✅ User management (admin list/deactivate)
✅ Seller search via eBay's official Browse API (no ToS-violating scraping)
✅ Public website / email / phone / LinkedIn enrichment (robots.txt-respecting, never fabricated)
✅ AI lead scoring (0–100, A–F grade, reasoning) via OpenAI + LangGraph pipeline
✅ AI personalized cold email drafting
✅ CSV & Excel export with download
✅ Search history + full audit log
✅ Filtering, sorting, pagination on the leads table
✅ Responsive dashboard, dark theme, loading skeletons, toast notifications
✅ Structured logging, custom exception hierarchy, rate limiting, health checks
✅ Alembic migrations, Docker + docker-compose + nginx, GitHub Actions CI
✅ Backend (pytest) and frontend (vitest) test suites

## Known limitations / next steps

- The default `NullWebSearchProvider` performs no live web search — plug in a real provider (Bing Web
  Search API, SerpAPI, etc.) in `app/services/enrichment_service.py` to enable live website/LinkedIn
  discovery beyond a site the seller already links from their eBay listing.
- Search execution currently runs as a FastAPI background task; for high volume, switch to the
  included Celery/Redis config for a proper task queue.
- Playwright is included in requirements for future browser-based verification flows (e.g. confirming
  a "Contact Us" page renders before parsing) but the current enrichment pipeline uses lightweight
  HTTP fetches + BeautifulSoup, which is sufficient for most public sites and cheaper to run at scale.
