import os
import structlog
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

structlog.configure(
    processors=[
        structlog.processors.JSONRenderer()
    ]
)

from app.database import init_db
from app.routes import plan_router
from app.websocket import PlanWebSocketManager
from app.middleware.security import limiter
from app.schemas.plan import HealthResponse, WSInfoResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Workflow & Plan Generator",
    version="1.0.0",
    description=(
        "Autonomous Multi-Agent Business Intelligence & Execution Platform.\n\n"
        "Submits a business scenario to a 7-agent LangGraph pipeline "
        "(Orchestrator → Memory → Research → Strategy → Critic → Planner → QA → Formatter) "
        "running asynchronously via Celery.\n\n"
        "**Workflow:**\n"
        "1. `POST /api/v1/plan/generate` — submit scenario, receive `job_id`\n"
        "2. Connect to `WS /api/v1/ws/plan/{job_id}` for live agent logs\n"
        "3. `GET /api/v1/plan/{job_id}` — poll for final structured output\n"
        "4. `GET /api/v1/plan/{job_id}/traces` — inspect per-agent timing and tokens\n\n"
        "**Rate limit:** 5 requests per minute per IP on the generate endpoint."
    ),
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(plan_router)

ws_manager = PlanWebSocketManager()


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["health"],
    summary="Health check",
    description="Returns `healthy` when the API is reachable. Does not verify DB or Redis connectivity.",
)
async def health():
    return HealthResponse(status="healthy")


@app.websocket("/api/v1/ws/plan/{job_id}")
async def websocket_plan(websocket: WebSocket, job_id: str):
    await ws_manager.connect(websocket, job_id)


@app.get(
    "/api/v1/ws/plan/{job_id}/info",
    tags=["plan"],
    summary="WebSocket stream info (documentation only)",
    description=(
        "**This endpoint is for documentation purposes only — do not call it via HTTP.**\n\n"
        "Connect via WebSocket to `ws://<host>/api/v1/ws/plan/{job_id}` to receive "
        "real-time agent execution events as JSON messages.\n\n"
        "**Message types:**\n\n"
        "```json\n"
        '// Agent trace event\n'
        '{"type": "trace", "agent": "ResearchAgent", "status": "started", '
        '"latency_ms": 0, "timestamp": "2024-01-15T10:30:00Z"}\n\n'
        "// Log line\n"
        '{"type": "log", "text": "[ResearchAgent] Searching: fitness app competitors India"}\n\n'
        "// Completion signal\n"
        '{"type": "log", "text": "PLAN_GENERATION_COMPLETE", "status": "completed"}\n\n'
        "// Terminal status (triggers client to fetch result)\n"
        '"[FINAL] completed"\n'
        "```\n\n"
        "The connection closes automatically when the job reaches `completed` or `failed`."
    ),
    include_in_schema=True,
    response_model=WSInfoResponse,
)
async def websocket_info(job_id: str):
    return WSInfoResponse()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)