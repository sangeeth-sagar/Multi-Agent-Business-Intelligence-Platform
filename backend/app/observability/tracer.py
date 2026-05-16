import time
import json
from typing import Optional, Any, Callable
from datetime import datetime
import redis
import structlog

from app.config import get_settings
from app.database import SessionLocal
from app.models.plan import AgentTrace

logger = structlog.get_logger()

TOKEN_COST_PER_1K = 0.002


class Tracer:
    def __init__(self):
        self.settings = get_settings()
        self._redis_client: Optional[redis.Redis] = None

    def _get_redis(self) -> redis.Redis:
        if self._redis_client is None:
            self._redis_client = redis.from_url(self.settings.redis_url)
        return self._redis_client

    def trace(
        self,
        agent_name: str,
        job_id: str,
        status: str = "started"
    ) -> "TraceContext":
        return TraceContext(
            agent_name=agent_name,
            job_id=job_id,
            status=status,
            tracer=self
        )

    def _save_trace(
        self,
        agent_name: str,
        job_id: str,
        start_time: datetime,
        end_time: datetime,
        latency_ms: float,
        input_tokens: int,
        output_tokens: int,
        status: str,
        error_message: Optional[str] = None
    ) -> None:
        db = SessionLocal()
        try:
            trace = AgentTrace(
                job_id=job_id,
                agent_name=agent_name,
                start_time=start_time,
                end_time=end_time,
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                status=status,
                error_message=error_message
            )
            db.add(trace)
            db.commit()
            logger.info(
                "trace_saved",
                job_id=job_id,
                agent=agent_name,
                latency_ms=latency_ms,
                status=status
            )
        except Exception as e:
            logger.error("trace_save_failed", job_id=job_id, error=str(e))
            db.rollback()
        finally:
            db.close()

    def _publish_trace(self, job_id: str, event: dict) -> None:
        try:
            redis_client = self._get_redis()
            redis_client.publish(f"traces:{job_id}", json.dumps(event))
        except Exception as e:
            logger.warning("trace_publish_failed", job_id=job_id, error=str(e))


class TraceContext:
    def __init__(
        self,
        agent_name: str,
        job_id: str,
        status: str,
        tracer: Tracer
    ):
        self.agent_name = agent_name
        self.job_id = job_id
        self.status = status
        self.tracer = tracer
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        self.input_tokens: int = 0
        self.output_tokens: int = 0
        self._entered = False
        self._exited = False

    def __enter__(self):
        self.start_time = datetime.utcnow()
        self._entered = True
        self.tracer._publish_trace(self.job_id, {
            "type": "trace",
            "agent": self.agent_name,
            "status": "started",
            "timestamp": self.start_time.isoformat()
        })
        logger.info("trace_started", job_id=self.job_id, agent=self.agent_name)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = datetime.utcnow()
        self._exited = True

        if exc_type is not None:
            self.status = "error"
            error_message = str(exc_val) if exc_val else "Unknown error"
        else:
            self.status = "success"
            error_message = None

        latency_ms = (self.end_time - self.start_time).total_seconds() * 1000

        self.tracer._save_trace(
            agent_name=self.agent_name,
            job_id=self.job_id,
            start_time=self.start_time,
            end_time=self.end_time,
            latency_ms=latency_ms,
            input_tokens=self.input_tokens,
            output_tokens=self.output_tokens,
            status=self.status,
            error_message=error_message
        )

        self.tracer._publish_trace(self.job_id, {
            "type": "trace",
            "agent": self.agent_name,
            "status": self.status,
            "latency_ms": latency_ms,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "timestamp": self.end_time.isoformat()
        })

        logger.info(
            "trace_completed",
            job_id=self.job_id,
            agent=self.agent_name,
            latency_ms=latency_ms,
            status=self.status
        )

        return False


def estimate_cost(input_tokens: int, output_tokens: int) -> float:
    total_tokens = input_tokens + output_tokens
    return (total_tokens / 1000) * TOKEN_COST_PER_1K


class TokenTracker:
    def __init__(self):
        self.tokens: dict[str, dict[str, int]] = {}

    def add(self, agent_name: str, input_tokens: int, output_tokens: int) -> None:
        if agent_name not in self.tokens:
            self.tokens[agent_name] = {"input": 0, "output": 0}
        self.tokens[agent_name]["input"] += input_tokens
        self.tokens[agent_name]["output"] += output_tokens

    def get_total(self) -> dict[str, int]:
        total_input = sum(t["input"] for t in self.tokens.values())
        total_output = sum(t["output"] for t in self.tokens.values())
        return {"input": total_input, "output": total_output, "total": total_input + total_output}

    def get_cost(self) -> float:
        totals = self.get_total()
        return estimate_cost(totals["input"], totals["output"])

    def get_by_agent(self) -> dict[str, dict[str, int]]:
        return self.tokens.copy()

    def reset(self) -> None:
        self.tokens = {}


tracer = Tracer()
token_tracker = TokenTracker()