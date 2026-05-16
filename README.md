# Autonomous Multi-Agent Business Intelligence & Execution Platform

A FastAPI-based platform that orchestrates 8 specialized AI agents to generate comprehensive business intelligence reports through a LangGraph workflow. Submit a business scenario and receive a complete GTM strategy, competitor analysis, pricing strategy, content plan, and growth experiments — generated autonomously by collaborating AI agents.

## Architecture

```
User Input
│
▼
FastAPI (main.py)
│  POST /api/v1/plan/generate
│
▼ ─────────────────────────────
│  Celery Worker (worker.py)   │
│ ─────────────────────────────
│
▼ ─────────────────────────────
│  LangGraph Workflow          │
│  (services/workflow.py)      │
│                              │
│  ┌─────────────────────┐     │
│  │  OrchestratorAgent  │     │
│  └──────────┬──────────┘     │
│             ▼                │
│  ┌─────────────────────┐     │
│  │    MemoryAgent      │◄─── retrieve (ChromaDB)
│  └──────────┬──────────┘     │
│             ▼                │
│  ┌─────────────────────┐     │
│  │   ResearchAgent     │     │ Tavily + DuckDuckGo
│  └──────────┬──────────┘     │
│             ▼                │
│  ┌─────────────────────┐     │
│  │   StrategyAgent     │     │
│  └──────────┬──────────┘     │
│             ▼                │
│  ┌─────────────────────┐     │
│  │    CriticAgent      │─────┼── retry if fail (max 1)
│  └──────────┬──────────┘     │
│             ▼ (pass)         │
│  ┌─────────────────────┐     │
│  │    PlannerAgent     │     │
│  └──────────┬──────────┘     │
│             ▼                │
│  ┌─────────────────────┐     │
│  │      QAAgent        │     │
│  └──────────┬──────────┘     │
│             ▼                │
│  ┌─────────────────────┐     │
│  │   FormatterAgent    │     │
│  └──────────┬──────────┘     │
│             ▼                │
│  ┌─────────────────────┐     │
│  │    MemoryAgent      │◄─── store (ChromaDB)
│  └─────────────────────┘     │
│                              │
└──────────────────────────────┘
                │
                ▼
        PostgreSQL + Redis pub/sub
                │
                ▼
        Vue 3 Frontend (WebSocket + REST)
```

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (local install or Docker)
- Redis (local install or Docker)
- Google AI Studio API key → [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
- Tavily API key → [app.tavily.com](https://app.tavily.com)

## Quick Start

### 1. Clone the repository

```bash
git clone <repo-url>
cd business_agent
```

### 2. Start infrastructure (Redis + PostgreSQL)

```bash
docker compose up -d
```

Or if running locally without Docker:

```bash
# Windows — start PostgreSQL service
# Then create database:
psql -U postgres
CREATE USER "user" WITH PASSWORD 'password';
CREATE DATABASE business_planner OWNER "user";
\q

# Start Redis
redis-server
```

### 3. Backend setup

```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt

# Copy environment template and fill in your API keys
cp app/.env.example app/.env
# Open app/.env and set GOOGLE_API_KEY and TAVILY_API_KEY

# Run database migrations
alembic upgrade head

# Start the FastAPI server
uvicorn main:app --reload --port 8000
```

### 4. Start Celery worker (new terminal)

```bash
cd backend
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Windows — must use --pool=solo (prefork not supported on Windows)
celery -A app.worker worker --loglevel=info --pool=solo -n worker1@%h

# Mac/Linux
celery -A app.worker worker --loglevel=info
```

### 5. Start Celery Beat scheduler (new terminal — optional)

Beat runs the cleanup task every 5 minutes to mark stale jobs as FAILED.

```bash
cd backend
venv\Scripts\activate
celery -A app.worker beat --loglevel=info
```

### 6. Frontend setup (new terminal)

```bash
cd frontend
npm install
npm run dev
```

### 7. Open the application

- **Frontend**: [http://localhost:5173](http://localhost:5173)
- **API docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health check**: [http://localhost:8000/health](http://localhost:8000/health)

## Environment Variables

Copy `backend/app/.env.example` to `backend/app/.env` and fill in your values.

| Variable | Description | Required |
|---|---|---|
| `GOOGLE_API_KEY` | Gemini API key from Google AI Studio | ✅ Yes |
| `TAVILY_API_KEY` | Tavily search API key | ✅ Yes |
| `DATABASE_URL` | PostgreSQL connection string | ✅ Yes |
| `REDIS_URL` | Redis connection string | ✅ Yes |
| `CORS_ORIGINS` | Allowed frontend origins (comma-separated) | No (default: localhost:5173) |
| `COST_LIMIT_USD` | Max LLM spend per job in USD | No (default: 1.00) |
| `MAX_CRITIQUE_RETRIES` | Max strategy revision loops | No (default: 1) |
| `RATE_LIMIT_REQUESTS_PER_MINUTE` | API rate limit per IP | No (default: 5) |

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/plan/generate` | Submit a new business scenario |
| `GET` | `/api/v1/plan/{job_id}` | Get job status and full result |
| `GET` | `/api/v1/plan/history` | List past jobs for current IP |
| `GET` | `/api/v1/plan/{job_id}/traces` | Get per-agent execution traces |
| `GET` | `/api/v1/plan/system-health` | Detailed system health check |
| `WS` | `/api/v1/ws/plan/{job_id}` | Live log and trace stream |

Full interactive docs available at [localhost:8000/docs](http://localhost:8000/docs).

## Agent Descriptions

| Agent | Responsibility |
|---|---|
| `OrchestratorAgent` | Parses user prompt into structured metadata — company, product, target audience, goals, constraints |
| `MemoryAgent` | ChromaDB retrieval at start (finds similar past plans); storage at end (persists full output) |
| `ResearchAgent` | Web research via Tavily + DuckDuckGo fallback — competitor data, market signals, pricing benchmarks |
| `StrategyAgent` | Generates GTM strategy, competitive positioning, pricing strategy, content plan, growth experiments |
| `CriticAgent` | Reviews strategy for hallucinations, logical gaps, weak reasoning — returns pass/fail with severity ratings |
| `PlannerAgent` | Converts approved strategy into a week-by-week execution plan with owners and success metrics |
| `QAAgent` | Validates output completeness — checks all required sections, sets qa_score (0.0–1.0) |
| `FormatterAgent` | Formats final output into structured JSON and human-readable Markdown report |

## Example Scenario

```
We are launching an AI-powered fitness app for working professionals in India.
Create a GTM strategy, competitor analysis, pricing strategy, content plan,
and growth experiments.

Constraints:
- Budget limit: $10,000
- Launch in 90 days
- Target metro cities only
```

Expected output includes:
- GTM strategy with channel recommendations
- Competitor analysis (HealthifyMe, Cult.fit, Fittr)
- Pricing strategy with tier breakdown
- Content plan for acquisition
- Growth experiments with success metrics
- 17-task week-by-week execution plan

## Running Tests

```bash
cd backend
pytest tests/ -v
```

## Project Structure

```
business_agent/
├── backend/
│   ├── main.py                    # FastAPI entry point + app setup
│   ├── requirements.txt           # Python dependencies
│   ├── alembic.ini                # Database migration config
│   ├── ruff.toml                  # Python linting config
│   ├── app/
│   │   ├── agents/                # 8 specialized AI agents
│   │   │   ├── base.py            # BaseAgent + PlanState TypedDict
│   │   │   ├── orchestrator_agent.py
│   │   │   ├── memory_agent.py
│   │   │   ├── research_agent.py
│   │   │   ├── strategy_agent.py
│   │   │   ├── critic_agent.py
│   │   │   ├── planner_agent.py
│   │   │   ├── qa_agent.py
│   │   │   └── formatter_agent.py
│   │   ├── services/
│   │   │   └── workflow.py        # LangGraph StateGraph definition
│   │   ├── memory/
│   │   │   └── chroma_store.py    # ChromaDB vector store wrapper
│   │   ├── observability/
│   │   │   └── tracer.py          # Agent tracing + token tracking
│   │   ├── routes/
│   │   │   └── plan.py            # REST API endpoints
│   │   ├── websocket/
│   │   │   └── connection.py      # WebSocket streaming manager
│   │   ├── middleware/
│   │   │   └── security.py        # Rate limiting + security
│   │   ├── utils/
│   │   │   └── pubsub.py          # Redis pub/sub helper
│   │   ├── config.py              # Settings (pydantic-settings)
│   │   ├── database.py            # SQLAlchemy engine + session
│   │   ├── models/
│   │   │   └── plan.py            # Plan + AgentTrace DB models
│   │   ├── schemas/
│   │   │   └── plan.py            # Pydantic request/response schemas
│   │   ├── llm_router.py          # Multi-model LLM routing + fallback
│   │   ├── worker.py              # Celery task definitions
│   │   └── .env.example           # Environment variable template
│   ├── alembic/                   # Database migrations
│   └── tests/                     # Pytest test suite
├── frontend/
│   ├── src/
│   │   ├── components/            # Vue 3 UI components
│   │   │   ├── AgentTimeline.vue  # Agent pipeline progress
│   │   │   ├── ExecutionTerminal.vue # Live log stream
│   │   │   ├── PlanOutput.vue     # Final report display
│   │   │   ├── ConfigPanel.vue    # Input form
│   │   │   ├── StatsBar.vue       # Job metrics
│   │   │   └── WorkflowGraph.vue  # Pipeline visualization
│   │   └── composables/
│   │       ├── usePlanJob.js      # WebSocket + job state
│   │       └── useHealth.js       # Health polling
│   ├── .eslintrc.json             # ESLint config
│   └── package.json
├── docker-compose.yml             # Redis + PostgreSQL services
├── .gitignore
└── README.md
```

## License

MIT