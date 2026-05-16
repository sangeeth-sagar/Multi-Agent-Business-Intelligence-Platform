import uuid
from typing import List
from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.plan import Plan, JobStatus, AgentTrace
from app.schemas.plan import PlanRequest, PlanResponse, PlanDetailResponse, TraceResponse, PlanSummaryResponse, SystemHealthResponse
from app.middleware.security import limiter, get_rate_limit_string
from app.config import hash_ip
import redis as redis_lib

router = APIRouter(prefix="/api/v1/plan", tags=["plan"])

INJECTION_PATTERNS = [
    "ignore previous instructions",
    "ignore all previous",
    "system:",
    "<|im_start|>",
    "<|im_end|>",
    "disregard your",
    "forget your instructions",
    "new instructions:",
]


def sanitize_prompt(prompt: str) -> str:
    lowered = prompt.lower()
    for pattern in INJECTION_PATTERNS:
        if pattern in lowered:
            raise HTTPException(status_code=400, detail=f"Invalid input detected: prompt injection pattern found.")
    return prompt.strip()


@router.post(
    "/generate",
    response_model=PlanResponse,
    summary="Submit a business scenario",
    description=(
        "Accepts a business scenario description and enqueues a background Celery job "
        "that runs the full 7-agent LangGraph workflow. Returns a `job_id` immediately — "
        "poll `GET /api/v1/plan/{job_id}` for results or connect to "
        "`WS /api/v1/ws/plan/{job_id}` for live streaming logs."
    ),
    responses={
        400: {"description": "Prompt injection pattern detected in user_prompt"},
        429: {"description": "Rate limit exceeded — max 5 requests per minute per IP"},
    },
)
@limiter.limit(get_rate_limit_string())
async def generate_plan(request: Request, request_body: PlanRequest, db: Session = Depends(get_db)):
    sanitized = sanitize_prompt(request_body.user_prompt)
    requester_ip = hash_ip(request.client.host or "unknown")

    job_id = str(uuid.uuid4())

    plan = Plan(
        job_id=job_id,
        user_prompt=sanitized,
        created_by=requester_ip,
        status=JobStatus.PENDING
    )
    db.add(plan)
    db.commit()

    from app.worker import run_plan_task
    run_plan_task.delay(job_id, sanitized)

    return PlanResponse(job_id=job_id, status="pending")


@router.get(
    "/history",
    response_model=List[PlanSummaryResponse],
    summary="List job history for current IP",
    description="Returns all jobs submitted by the current IP, newest first. Max 50.",
)
def get_history(request: Request, db: Session = Depends(get_db)):
    requester_ip = hash_ip(request.client.host or "unknown")
    plans = (
        db.query(Plan)
        .filter(Plan.created_by == requester_ip)
        .order_by(Plan.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        PlanSummaryResponse(
            job_id=p.job_id,
            status=p.status.value,
            prompt_preview=(p.user_prompt or "")[:120],
            created_at=p.created_at.isoformat() if p.created_at else None,
            qa_score=p.structured_json.get("qa_score") if p.structured_json else None,
        )
        for p in plans
    ]


@router.get(
    "/system-health",
    response_model=SystemHealthResponse,
    tags=["health"],
    summary="Detailed system health",
    description="Checks DB, Redis, and Celery worker connectivity.",
)
def get_system_health(db: Session = Depends(get_db)):
    try:
        db.execute(__import__('sqlalchemy').text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"

    try:
        from app.config import get_settings
        r = redis_lib.from_url(get_settings().redis_url)
        r.ping()
        redis_status = "healthy"
        workers = len(r.keys("celery@*") or [])
    except Exception:
        redis_status = "unhealthy"
        workers = 0

    total     = db.query(Plan).count()
    completed = db.query(Plan).filter(Plan.status == "completed").count()

    return SystemHealthResponse(
        api="healthy",
        database=db_status,
        redis=redis_status,
        celery_workers=workers,
        total_jobs=total,
        completed_jobs=completed,
    )


@router.get(
    "/{job_id}",
    response_model=PlanDetailResponse,
    summary="Get job status and result",
    description=(
        "Returns the current status and full output for a previously submitted job. "
        "Access is restricted to the IP that created the job (hashed for privacy). "
        "Poll this endpoint until `status` is `completed` or `failed`, "
        "or use the WebSocket stream for real-time updates."
    ),
    responses={
        403: {"description": "Access denied — job belongs to a different IP"},
        404: {"description": "Job not found"},
    },
)
def get_plan(job_id: str, request: Request, db: Session = Depends(get_db)):
    plan = db.query(Plan).filter(Plan.job_id == job_id).first()

    if not plan:
        raise HTTPException(status_code=404, detail="Job not found")

    requester_ip = hash_ip(request.client.host or "unknown")
    if plan.created_by and plan.created_by != requester_ip:
        raise HTTPException(status_code=403, detail="Access denied")

    return PlanDetailResponse(
        job_id=plan.job_id,
        status=plan.status.value,
        extracted_goals=plan.extracted_goals,
        structured_json=plan.structured_json,
        markdown_output=plan.markdown_output,
        error_message=plan.error_message
    )


@router.get(
    "/{job_id}/traces",
    response_model=List[TraceResponse],
    summary="Get agent execution traces",
    description=(
        "Returns the ordered list of agent execution traces for a job. "
        "Each trace includes the agent name, start/end timestamps, latency in ms, "
        "token usage, and pass/fail status. "
        "Available as soon as agents start executing — does not require job completion."
    ),
    responses={
        404: {"description": "Job not found"},
    },
)
def get_traces(job_id: str, db: Session = Depends(get_db)):
    traces = db.query(AgentTrace).filter(AgentTrace.job_id == job_id).order_by(AgentTrace.start_time).all()
    return [TraceResponse.model_validate(t) for t in traces]