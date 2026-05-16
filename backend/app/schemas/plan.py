from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal
from datetime import datetime


class PlanRequest(BaseModel):
    user_prompt: str = Field(
        ...,
        min_length=10,
        max_length=10000,
        description="Full business scenario description. Include company, product, target audience, goals, and constraints.",
        examples=[
            "We are launching an AI-powered fitness app for working professionals in India. "
            "Create a GTM strategy, competitor analysis, pricing strategy, content plan, and growth experiments."
        ],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "user_prompt": (
                        "We are launching an AI-powered fitness app for working professionals in India. "
                        "Create a GTM strategy, competitor analysis, pricing strategy, content plan, "
                        "and growth experiments."
                    )
                }
            ]
        }
    )


class PlanResponse(BaseModel):
    job_id: str = Field(..., description="UUID of the created background job", examples=["3f7a1c2e-9d4b-4e8f-b6a1-123456789abc"])
    status: Literal["pending", "processing", "completed", "failed"] = Field(
        ..., description="Current job status", examples=["pending"]
    )


class PlanDetailResponse(BaseModel):
    job_id: str = Field(..., description="UUID of the job", examples=["3f7a1c2e-9d4b-4e8f-b6a1-123456789abc"])
    status: Literal["pending", "processing", "completed", "failed"] = Field(
        ..., description="Current job status"
    )
    extracted_goals: Optional[list] = Field(None, description="Goals extracted by the Orchestrator agent")
    structured_json: Optional[dict] = Field(None, description="Full structured output from the Formatter agent")
    markdown_output: Optional[str] = Field(None, description="Human-readable Markdown business plan")
    error_message: Optional[str] = Field(None, description="Error detail if status is 'failed'")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "job_id": "3f7a1c2e-9d4b-4e8f-b6a1-123456789abc",
                    "status": "completed",
                    "extracted_goals": ["Acquire 10,000 users in 90 days", "Achieve 4.5+ App Store rating"],
                    "structured_json": {
                        "gtm_strategy": "Launch via corporate wellness partnerships...",
                        "pricing_strategy": "Freemium — free tier + ₹499/month pro",
                        "content_plan": "LinkedIn thought-leadership + YouTube workout demos",
                        "competitor_analysis": "Cult.fit dominates gyms; HealthifyMe owns calorie tracking",
                        "growth_experiments": ["Referral bonus: 1 free month per 3 referrals"],
                    },
                    "markdown_output": "# Business Plan for FitPro AI\n\n## GTM Strategy\n...",
                    "error_message": None,
                }
            ]
        }
    )


class TraceResponse(BaseModel):
    id: int = Field(..., description="Auto-incremented trace record ID", examples=[1])
    job_id: str = Field(..., description="Parent job UUID", examples=["3f7a1c2e-9d4b-4e8f-b6a1-123456789abc"])
    agent_name: str = Field(..., description="Name of the agent that produced this trace", examples=["ResearchAgent"])
    start_time: datetime = Field(..., description="UTC timestamp when agent execution started")
    end_time: Optional[datetime] = Field(None, description="UTC timestamp when agent execution completed")
    latency_ms: Optional[float] = Field(None, description="Elapsed time in milliseconds", examples=[1243.7])
    input_tokens: int = Field(0, description="Estimated input tokens consumed", examples=[412])
    output_tokens: int = Field(0, description="Estimated output tokens produced", examples=[318])
    status: str = Field(..., description="Execution status: started | success | error", examples=["success"])
    error_message: Optional[str] = Field(None, description="Error detail if status is 'error'")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "job_id": "3f7a1c2e-9d4b-4e8f-b6a1-123456789abc",
                    "agent_name": "ResearchAgent",
                    "start_time": "2024-01-15T10:30:00Z",
                    "end_time": "2024-01-15T10:31:14Z",
                    "latency_ms": 1243.7,
                    "input_tokens": 412,
                    "output_tokens": 318,
                    "status": "success",
                    "error_message": None,
                }
            ]
        },
    )


class HealthResponse(BaseModel):
    status: Literal["healthy", "degraded"] = Field(
        ..., description="API availability status", examples=["healthy"]
    )
    model_config = ConfigDict(
        json_schema_extra={"examples": [{"status": "healthy"}]}
    )


class WSInfoResponse(BaseModel):
    message: str = Field(
        default="Connect via WebSocket — see description above.",
        description="Documentation stub — this HTTP endpoint is never called at runtime."
    )
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"message": "Connect via WebSocket — see description above."}]
        }
    )


class PlanSummaryResponse(BaseModel):
    job_id: str = Field(..., description="Job UUID")
    status: Literal["pending", "processing", "completed", "failed"]
    prompt_preview: str = Field(..., description="First 120 chars of the prompt")
    created_at: Optional[str] = Field(None, description="ISO timestamp")
    qa_score: Optional[float] = Field(None, description="QA score 0-1")

    model_config = ConfigDict(from_attributes=True)


class SystemHealthResponse(BaseModel):
    api: str = Field(default="healthy")
    database: str
    redis: str
    celery_workers: int
    total_jobs: int
    completed_jobs: int