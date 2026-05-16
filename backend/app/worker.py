import os
import json
from dotenv import load_dotenv
from celery import Celery

load_dotenv()

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery("workflow_planner", broker=redis_url, backend=redis_url)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    worker_pool="solo",        
    worker_concurrency=1,      
    task_acks_late=True,
    task_reject_on_worker_lost=True,
)

celery_app.conf.beat_schedule = {
    "cleanup-stale-pending-jobs": {
        "task": "app.worker.cleanup_stale_jobs",
        "schedule": 300.0,
    },
}
celery_app.conf.timezone = "UTC"


from app.utils.pubsub import publish_log


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def run_plan_task(self, job_id: str, user_prompt: str):
    from app.database import SessionLocal
    from app.models.plan import Plan, JobStatus
    from app.services.workflow import run_plan_workflow
    from app.observability.tracer import token_tracker
    from app.config import get_settings

    token_tracker.reset()

    settings = get_settings()
    db = SessionLocal()
    plan = None

    try:
        plan = db.query(Plan).filter(Plan.job_id == job_id).first()
        if not plan:
            return {"status": "error", "message": "Job not found"}

        plan.status = JobStatus.PROCESSING
        db.commit()
        publish_log(job_id, json.dumps({"type": "log", "text": "Starting multi-agent workflow..."}))

        result = run_plan_workflow(job_id, user_prompt)

        cost = token_tracker.get_cost()
        if cost > settings.cost_limit_usd:
            raise Exception(f"Cost limit exceeded: ${cost:.4f} > ${settings.cost_limit_usd}")

        plan.extracted_goals = result.get("goals", [])
        structured = result.get("structured_json", {})
        structured["execution_plan"] = result.get("execution_plan", [])
        structured["qa_score"] = result.get("qa_score", 0.0)
        plan.structured_json = structured
        plan.markdown_output = result.get("markdown_output", "")
        plan.status = JobStatus.COMPLETED
        db.commit()

        publish_log(job_id, json.dumps({"type": "log", "text": "PLAN_GENERATION_COMPLETE", "status": "completed"}))
        return {"status": "completed", "job_id": job_id}

    except Exception as e:
        error_str = str(e)
        import re
        retry_after_match = re.search(r'retry in (\d+)', error_str, re.IGNORECASE)
        if retry_after_match:
            countdown = int(retry_after_match.group(1)) + 5
        else:
            countdown = 30 * (2 ** self.request.retries)

        if plan and self.request.retries >= 2:
            plan.status = JobStatus.FAILED
            plan.error_message = error_str
            db.commit()
            publish_log(job_id, json.dumps({
                "type": "log",
                "text": f"[FATAL] {error_str}",
                "status": "failed"
            }))
            return {"status": "failed", "job_id": job_id}

        publish_log(job_id, json.dumps({
            "type": "log",
            "text": f"[RETRY] Rate limited. Retrying in {countdown}s...",
        }))
        raise self.retry(exc=e, countdown=countdown, max_retries=3)
    finally:
        db.close()


@celery_app.task(name="app.worker.cleanup_stale_jobs")
def cleanup_stale_jobs():
    """
    Runs every 5 minutes via Celery Beat.
    Marks PENDING jobs older than 10 minutes as FAILED.
    Prevents jobs from being stuck in PENDING forever.
    """
    from datetime import datetime, timedelta
    import structlog
    from app.database import SessionLocal
    from app.models.plan import Plan, JobStatus

    logger = structlog.get_logger(__name__)
    db = SessionLocal()

    try:
        cutoff_time = datetime.utcnow() - timedelta(minutes=10)

        stale_jobs = db.query(Plan).filter(
            Plan.status == JobStatus.PENDING,
            Plan.created_at <= cutoff_time,
        ).all()

        count = len(stale_jobs)
        if count == 0:
            logger.info("cleanup_stale_jobs", stale_found=0)
            return {"cleaned": 0}

        for plan in stale_jobs:
            plan.status = JobStatus.FAILED
            plan.error_message = (
                f"Job timed out after 10 minutes in PENDING state. "
                f"The worker may have crashed or been restarted. "
                f"Please resubmit your request."
            )
            try:
                publish_log(
                    plan.job_id,
                    json.dumps({
                        "type": "log",
                        "text": "[System] Job timed out — marked as FAILED. Please resubmit.",
                        "status": "failed",
                    })
                )
            except Exception:
                pass

        db.commit()
        logger.info("cleanup_stale_jobs", stale_cleaned=count)
        return {"cleaned": count}

    except Exception as e:
        db.rollback()
        logger.error("cleanup_stale_jobs_error", error=str(e))
        return {"error": str(e)}
    finally:
        db.close()