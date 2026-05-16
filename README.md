# 🤖 Autonomous Multi-Agent Business Intelligence Platform

> Submit a business scenario — receive a complete GTM strategy, competitor analysis, pricing strategy, content plan, and growth experiments — generated autonomously by 8 collaborating AI agents.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Vue.js](https://img.shields.io/badge/Vue.js-3.x-4FC08D?style=flat&logo=vuedotjs&logoColor=white)](https://vuejs.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2-FF6B35?style=flat)](https://langchain-ai.github.io/langgraph/)
[![Celery](https://img.shields.io/badge/Celery-5.5-37814A?style=flat&logo=celery&logoColor=white)](https://docs.celeryq.dev)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5-FF6B6B?style=flat)](https://docs.trychroma.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Agent Descriptions](#agent-descriptions)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Environment Variables](#environment-variables)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Example Scenario](#example-scenario)
- [Running Tests](#running-tests)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Overview

This platform behaves like a small AI organisation with specialised departments. When you submit a business scenario, 8 AI agents collaborate in a directed LangGraph pipeline to:

1. **Parse** your prompt into structured business metadata
2. **Retrieve** context from past similar plans (vector memory)
3. **Research** competitors, market signals, and pricing benchmarks via live web search
4. **Formulate** a comprehensive GTM strategy, positioning, and growth experiments
5. **Critique** the strategy for hallucinations, gaps, and weak reasoning (with retry loop)
6. **Plan** a week-by-week execution roadmap with owners and success metrics
7. **Validate** output completeness across all required sections
8. **Format** everything into structured JSON + Markdown for the frontend

Real-time agent logs stream to the browser via WebSocket. Results persist in PostgreSQL with full per-agent trace data (latency, token usage, cost estimate).

---

## Tech Stack

### Backend
| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **API Framework** | [FastAPI](https://fastapi.tiangolo.com) | 0.115 | REST API + WebSocket endpoints |
| **ASGI Server** | [Uvicorn](https://www.uvicorn.org) | 0.34 | Async HTTP server |
| **Task Queue** | [Celery](https://docs.celeryq.dev) | 5.5 | Async background job processing |
| **Message Broker** | [Redis](https://redis.io) | 7 | Celery broker + pub/sub log streaming |
| **Database** | [PostgreSQL](https://www.postgresql.org) | 15 | Job state + agent trace persistence |
| **ORM** | [SQLAlchemy](https://sqlalchemy.org) | 2.0 | Database models + sessions |
| **Migrations** | [Alembic](https://alembic.sqlalchemy.org) | 1.14 | Schema version control |
| **AI Orchestration** | [LangGraph](https://langchain-ai.github.io/langgraph/) | 0.2 | Stateful multi-agent graph |
| **LLM Framework** | [LangChain](https://langchain.com) | 0.3 | LLM abstraction + tool wrappers |
| **LLM Provider** | [Google Gemini](https://ai.google.dev) | 2.5 Flash-Lite | Language model for all agents |
| **Vector Store** | [ChromaDB](https://docs.trychroma.com) | 0.5 | Long-term semantic memory |
| **Embeddings** | Google Generative AI | embedding-001 | Text embedding for ChromaDB |
| **Web Search** | [Tavily](https://tavily.com) | 0.5 | Primary research search API |
| **Search Fallback** | [DuckDuckGo](https://duckduckgo.com) | 6.3 | Fallback when Tavily unavailable |
| **Rate Limiting** | [SlowAPI](https://github.com/laurentS/slowapi) | 0.1 | Per-IP request rate limiting |
| **Logging** | [structlog](https://structlog.org) | 25.1 | Structured JSON logging |
| **Validation** | [Pydantic](https://docs.pydantic.dev) | 2.10 | Request/response schema validation |
| **Observability** | OpenTelemetry | 1.29 | Agent tracing instrumentation |

### Frontend
| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **UI Framework** | [Vue 3](https://vuejs.org) | 3.x | Reactive component framework |
| **Build Tool** | [Vite](https://vitejs.dev) | 5.x | Dev server + production bundler |
| **CSS** | [Tailwind CSS](https://tailwindcss.com) | 3.4 | Utility-first styling |
| **Markdown** | [marked.js](https://marked.js.org) | — | Render Markdown plan output |
| **Real-time** | WebSocket (native) | — | Live agent log streaming |
| **HTTP** | fetch (native) | — | REST API calls |

### Infrastructure
| Component | Technology | Notes |
|---|---|---|
| **Containerisation** | [Docker Compose](https://docs.docker.com/compose/) | Redis + PostgreSQL only |
| **Backend runtime** | Local Python venv | Uvicorn + Celery run locally |
| **Frontend runtime** | Local Node.js | Vite dev server |

---

## Architecture

```
User Input
│
▼
FastAPI (main.py)
│  POST /api/v1/plan/generate
│
▼ ─────────────────────────────────────────────
│            Celery Worker (worker.py)         │
│ ─────────────────────────────────────────────
│
▼ ─────────────────────────────────────────────
│         LangGraph Workflow                   │
│         (services/workflow.py)               │
│                                              │
│  ┌─────────────────────────┐                 │
│  │    OrchestratorAgent    │  Parse prompt   │
│  └────────────┬────────────┘                 │
│               ▼                              │
│  ┌─────────────────────────┐                 │
│  │      MemoryAgent        │◄── ChromaDB     │
│  └────────────┬────────────┘    (retrieve)   │
│               ▼                              │
│  ┌─────────────────────────┐                 │
│  │     ResearchAgent       │◄── Tavily /     │
│  └────────────┬────────────┘    DuckDuckGo   │
│               ▼                              │
│  ┌─────────────────────────┐                 │
│  │     StrategyAgent       │                 │
│  └────────────┬────────────┘                 │
│               ▼                              │
│  ┌─────────────────────────┐                 │
│  │      CriticAgent        │──── retry ──────┤
│  └────────────┬────────────┘   (if fail,     │
│               │ (pass)          back to       │
│               ▼                Strategy)      │
│  ┌─────────────────────────┐                 │
│  │     PlannerAgent        │                 │
│  └────────────┬────────────┘                 │
│               ▼                              │
│  ┌─────────────────────────┐                 │
│  │       QAAgent           │                 │
│  └────────────┬────────────┘                 │
│               ▼                              │
│  ┌─────────────────────────┐                 │
│  │    FormatterAgent       │                 │
│  └────────────┬────────────┘                 │
│               ▼                              │
│  ┌─────────────────────────┐                 │
│  │      MemoryAgent        │──► ChromaDB     │
│  └─────────────────────────┘    (store)      │
│                                              │
└──────────────────────────────────────────────┘
                │
                ▼
    PostgreSQL (results + traces)
    Redis pub/sub (live log streaming)
                │
                ▼
    Vue 3 Frontend
    ├── WebSocket → ExecutionTerminal (live logs)
    ├── AgentTimeline (pipeline progress)
    ├── WorkflowGraph (DAG visualisation)
    ├── PlanOutput (final report + tabs)
    └── StatsBar (tokens, cost, QA score)
```

### Data flow
1. `POST /api/v1/plan/generate` validates the prompt, creates a `PENDING` job in PostgreSQL, enqueues a Celery task, and returns `job_id` immediately.
2. The Celery worker picks up the task and runs the LangGraph workflow. Each agent publishes JSON trace events to Redis (`plan:{job_id}` channel).
3. The browser WebSocket connection subscribes to the Redis channel and forwards events to the frontend in real time.
4. On completion the worker writes the full result to PostgreSQL and publishes a terminal `{"status":"completed"}` event, which closes the WebSocket.
5. The frontend fetches the final result via `GET /api/v1/plan/{job_id}`.

---

## Agent Descriptions

| Agent | Model | Responsibility |
|---|---|---|
| `OrchestratorAgent` | gemini-2.5-flash-lite | Parses raw user prompt into structured fields: company, product, target audience, goals, constraints |
| `MemoryAgent` | — (ChromaDB) | Retrieves top-3 semantically similar past plans at start; stores full output at end |
| `ResearchAgent` | gemini-2.5-flash-lite | Web research via Tavily + DuckDuckGo fallback — competitor data, market signals, pricing benchmarks |
| `StrategyAgent` | gemini-2.5-flash-lite | Generates GTM strategy, competitive positioning, pricing strategy, content plan, growth experiments |
| `CriticAgent` | gemini-2.5-flash-lite | Reviews strategy for hallucinations, logical gaps, weak reasoning — returns `pass: bool` with severity-rated issues |
| `PlannerAgent` | gemini-2.5-flash-lite | Converts approved strategy into an 8-week execution plan with task owner, priority, and success metric per task |
| `QAAgent` | — (rule-based) | Validates output completeness — checks all required sections, sets `qa_score` (0.0–1.0) |
| `FormatterAgent` | gemini-2.5-flash-lite | Formats final output into structured JSON + human-readable Markdown report |

---

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.11+ | Earlier versions not tested |
| Node.js | 18+ | For the Vue 3 frontend |
| Docker + Docker Compose | Any recent | For Redis + PostgreSQL containers |
| Google AI Studio API key | — | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) — free tier works |
| Tavily API key | — | [app.tavily.com](https://app.tavily.com) — free tier (1,000 searches/month) |

---

## Quick Start

### 1. Clone the repository

```bash
git clone <repo-url>
cd business_agent
```

### 2. Start infrastructure

Starts Redis and PostgreSQL as Docker containers:

```bash
docker compose up -d
```

Verify they are running:

```bash
docker compose ps
```

### 3. Backend setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy and fill in environment variables
cp app/.env.example app/.env
# Edit app/.env — set GOOGLE_API_KEY and TAVILY_API_KEY at minimum

# Run database migrations
alembic upgrade head

# Start the API server
uvicorn main:app --reload --port 8000
```

API docs available at [http://localhost:8000/docs](http://localhost:8000/docs)

### 4. Start the Celery worker (new terminal)

```bash
cd backend
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Windows — prefork not supported, must use --pool=solo
celery -A app.worker worker --loglevel=info --pool=solo -n worker1@%h

# Mac/Linux
celery -A app.worker worker --loglevel=info
```

### 5. Start the Celery Beat scheduler (new terminal — optional)

Beat runs the cleanup task every 5 minutes to automatically mark stale `PENDING` jobs as `FAILED`.

```bash
cd backend
venv\Scripts\activate   # or source venv/bin/activate

celery -A app.worker beat --loglevel=info

# Or combine worker + beat in one process (development only):
celery -A app.worker worker --beat --loglevel=info --pool=solo
```

### 6. Frontend (new terminal)

```bash
cd frontend
npm install
npm run dev
```

### 7. Open the application

| URL | Description |
|---|---|
| [http://localhost:5173](http://localhost:5173) | Vue 3 frontend |
| [http://localhost:8000/docs](http://localhost:8000/docs) | Interactive API documentation (Swagger UI) |
| [http://localhost:8000/redoc](http://localhost:8000/redoc) | API documentation (ReDoc) |
| [http://localhost:8000/health](http://localhost:8000/health) | Basic health check |
| [http://localhost:8000/api/v1/plan/system-health](http://localhost:8000/api/v1/plan/system-health) | Detailed system health (DB + Redis + workers) |

---

## Environment Variables

Copy `backend/app/.env.example` to `backend/app/.env` and fill in your values.

| Variable | Required | Default | Description |
|---|---|---|---|
| `GOOGLE_API_KEY` | ✅ Yes | — | Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey) |
| `TAVILY_API_KEY` | ✅ Yes | — | Tavily search API key from [app.tavily.com](https://app.tavily.com) |
| `DATABASE_URL` | ✅ Yes | — | PostgreSQL connection string, e.g. `postgresql://user:password@localhost/business_planner` |
| `REDIS_URL` | ✅ Yes | `redis://localhost:6379/0` | Redis connection string |
| `CORS_ORIGINS` | No | `http://localhost:5173` | Comma-separated list of allowed frontend origins |
| `CHROMA_DB_PATH` | No | `./chroma_db` | Local directory for ChromaDB vector store persistence |
| `COST_LIMIT_USD` | No | `0.10` | Maximum LLM spend per job in USD — job aborts if exceeded |
| `MAX_CRITIQUE_RETRIES` | No | `1` | Maximum times CriticAgent can send strategy back for revision |
| `RATE_LIMIT_REQUESTS_PER_MINUTE` | No | `10` | API rate limit on `/generate` endpoint, per IP |

### Example `.env`

```dotenv
GOOGLE_API_KEY=AIza...
TAVILY_API_KEY=tvly-...
DATABASE_URL=postgresql://user:password@localhost/business_planner
REDIS_URL=redis://localhost:6379/0
CORS_ORIGINS=http://localhost:5173
CHROMA_DB_PATH=./chroma_db
COST_LIMIT_USD=0.10
MAX_CRITIQUE_RETRIES=1
RATE_LIMIT_REQUESTS_PER_MINUTE=10
```

---

## API Reference

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | None | Basic liveness check — returns `{"status":"healthy"}` |
| `GET` | `/api/v1/plan/system-health` | None | Detailed health — checks DB, Redis, Celery workers |
| `POST` | `/api/v1/plan/generate` | IP-based | Submit a business scenario — returns `job_id` immediately |
| `GET` | `/api/v1/plan/history` | IP-based | List past jobs for the current IP (newest first, max 50) |
| `GET` | `/api/v1/plan/{job_id}` | IP-based | Get job status and full result |
| `GET` | `/api/v1/plan/{job_id}/traces` | None | Per-agent execution traces (latency, tokens, status) |
| `WS` | `/api/v1/ws/plan/{job_id}` | None | Live log and trace stream — closes on job completion |

**Rate limit:** 10 requests per minute per IP on `POST /api/v1/plan/generate`.  
**Job ownership:** `GET /api/v1/plan/{job_id}` returns `403` if requested from a different IP than the one that created the job.

### Request / Response examples

**Submit a scenario**
```bash
curl -X POST http://localhost:8000/api/v1/plan/generate \
  -H "Content-Type: application/json" \
  -d '{"user_prompt": "We are launching an AI fitness app for working professionals in India..."}'
```
```json
{ "job_id": "d366760e-...", "status": "pending" }
```

**Poll for result**
```bash
curl http://localhost:8000/api/v1/plan/d366760e-...
```
```json
{
  "job_id": "d366760e-...",
  "status": "completed",
  "structured_json": { "title": "...", "gtm_strategy": "...", "qa_score": 0.83 },
  "markdown_output": "# Business Plan for...",
  "extracted_goals": [...]
}
```

**WebSocket stream**
```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/plan/d366760e-...')
ws.onmessage = (e) => {
  const msg = JSON.parse(e.data)
  // msg.type === "log"   → { type, text }
  // msg.type === "trace" → { type, agent, status, latency_ms, timestamp }
}
```

---

## Project Structure

```
business_agent/
│
├── backend/
│   ├── main.py                        # FastAPI app setup, lifespan, routes
│   ├── requirements.txt               # All Python dependencies (pinned)
│   ├── alembic.ini                    # Alembic migration config
│   ├── ruff.toml                      # Python linting rules
│   │
│   ├── app/
│   │   ├── config.py                  # Pydantic settings (env vars)
│   │   ├── database.py                # SQLAlchemy engine + session factory
│   │   ├── llm_router.py              # Task → model routing (gemini-2.5-flash-lite)
│   │   ├── worker.py                  # Celery task definitions + beat schedule
│   │   │
│   │   ├── agents/
│   │   │   ├── base.py                # BaseAgent ABC + PlanState TypedDict
│   │   │   ├── orchestrator_agent.py  # Prompt parsing
│   │   │   ├── memory_agent.py        # ChromaDB retrieve + store
│   │   │   ├── research_agent.py      # Tavily / DuckDuckGo web research
│   │   │   ├── strategy_agent.py      # GTM + positioning strategy
│   │   │   ├── critic_agent.py        # Strategy review + pass/fail
│   │   │   ├── planner_agent.py       # Week-by-week execution plan
│   │   │   ├── qa_agent.py            # Output completeness validation
│   │   │   └── formatter_agent.py     # JSON + Markdown formatting
│   │   │
│   │   ├── services/
│   │   │   └── workflow.py            # LangGraph StateGraph definition
│   │   │
│   │   ├── memory/
│   │   │   └── chroma_store.py        # ChromaDB wrapper (lazy singleton)
│   │   │
│   │   ├── observability/
│   │   │   └── tracer.py              # TraceContext, TokenTracker, Tracer
│   │   │
│   │   ├── routes/
│   │   │   └── plan.py                # All REST endpoints
│   │   │
│   │   ├── websocket/
│   │   │   └── connection.py          # Async Redis pub/sub → WebSocket
│   │   │
│   │   ├── middleware/
│   │   │   └── security.py            # SlowAPI rate limiter
│   │   │
│   │   ├── utils/
│   │   │   └── pubsub.py              # Redis publish helper (connection pool)
│   │   │
│   │   ├── models/
│   │   │   └── plan.py                # Plan + AgentTrace SQLAlchemy models
│   │   │
│   │   ├── schemas/
│   │   │   └── plan.py                # Pydantic request/response schemas
│   │   │
│   │   ├── .env.example               # Environment variable template
│   │   └── .env                       # Your local config (git-ignored)
│   │
│   ├── alembic/
│   │   └── versions/
│   │       ├── 001_add_agent_traces.py
│   │       └── 002_add_created_by.py
│   │
│   └── tests/
│       └── test_plan.py               # Async smoke tests (pytest + httpx)
│
├── frontend/
│   ├── index.html
│   ├── vite.config.js                 # Vite config + API proxy
│   ├── tailwind.config.js
│   ├── package.json
│   │
│   └── src/
│       ├── main.js                    # Vue app entry point
│       ├── App.vue                    # Root component + layout
│       ├── style.css                  # Global styles + CSS variables
│       │
│       ├── components/
│       │   ├── AgentTimeline.vue      # Pipeline progress (7 agent nodes)
│       │   ├── WorkflowGraph.vue      # Static SVG DAG with retry edge
│       │   ├── ExecutionTerminal.vue  # Live log stream (WebSocket)
│       │   ├── PlanOutput.vue         # Final report (4 tabs)
│       │   ├── StatsBar.vue           # Metrics (latency, cost, QA score)
│       │   ├── ConfigPanel.vue        # Scenario input form
│       │   ├── AppNavbar.vue
│       │   ├── AppSidebar.vue
│       │   └── AppFooter.vue
│       │
│       └── composables/
│           ├── usePlanJob.js          # WebSocket + job state management
│           └── useHealth.js           # Health polling (30s interval)
│
├── docker-compose.yml                 # Redis + PostgreSQL only
├── README.md
└── .gitignore
```

---

## Example Scenario

**Input:**
```
We are launching an AI-powered fitness app for working professionals in India.
Create a GTM strategy, competitor analysis, pricing strategy, content plan,
and growth experiments.

Constraints:
- Budget: $10,000
- Launch within 90 days
- Target metro cities only (Mumbai, Delhi, Bangalore, Chennai, Hyderabad)
```

**Output includes:**
- GTM strategy with channel breakdown (app stores, LinkedIn, corporate partnerships)
- Competitor analysis — HealthifyMe, Cult.fit, Fittr, Nike Training Club
- 3-tier pricing strategy with INR pricing and freemium model
- 8-week content plan for acquisition and retention
- 5 hypothesis-driven growth experiments with success metrics
- 17-task week-by-week execution plan with owners (Marketing, Engineering, Product, Sales)
- QA score showing section completeness
- Estimated LLM cost per run (~$0.01–$0.03)

**Approximate runtime:** 45–90 seconds depending on Tavily search latency and LLM response times.

---

## Running Tests

```bash
cd backend
source venv/bin/activate   # or venv\Scripts\activate on Windows

pytest tests/ -v
```

Tests cover:
- `GET /health` → 200
- `POST /api/v1/plan/generate` → 200, returns `job_id`
- `GET /api/v1/plan/<nonexistent>` → 404
- `POST /api/v1/plan/generate` with injection pattern → 400
- `GET /api/v1/plan/{job_id}/traces` → 200

---

## Troubleshooting

### Jobs stuck in PENDING

The Celery Beat scheduler marks stale jobs as FAILED after 10 minutes automatically. To trigger it manually:

```bash
cd backend
source venv/bin/activate
python -c "from app.worker import cleanup_stale_jobs; cleanup_stale_jobs.delay()"
```

Make sure both the **worker** and **beat** processes are running.

### `chromadb` file lock error on Windows

ChromaDB uses file locking that can conflict when multiple processes share the same `./chroma_db` directory. Run the Celery worker in `--pool=solo` mode (already documented above) and ensure only one worker process runs at a time on Windows.

### `alembic upgrade head` fails

Ensure PostgreSQL is running and `DATABASE_URL` in your `.env` is correct:

```bash
docker compose ps          # check postgres container is Up
psql $DATABASE_URL -c "SELECT 1"   # test connection
```

### WebSocket connection drops immediately

Check that the Celery worker is running and processing. If the job never starts, the WebSocket will have no messages and may time out. Check worker logs:

```bash
celery -A app.worker worker --loglevel=debug --pool=solo
```

### Gemini API errors (`404 model not found`)

Ensure you are using `gemini-2.5-flash-lite` — older model strings (`gemini-1.5-pro`, `gemini-pro`, `gemini-3.1-flash-lite`) are invalid or deprecated. Check `app/llm_router.py` — every entry in `ROUTING` should read `"gemini-2.5-flash-lite"`.

### Rate limit hit (`429 Too Many Requests`)

The API limits `/generate` to 10 requests per minute per IP. Wait 60 seconds and retry. Adjust `RATE_LIMIT_REQUESTS_PER_MINUTE` in `.env` for development.

---

## License

MIT — see [LICENSE](LICENSE) for details.
