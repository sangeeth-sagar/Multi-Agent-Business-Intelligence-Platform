import os
import redis

_redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
_r = redis.from_url(_redis_url, decode_responses=True)


def publish_log(job_id: str, log: str) -> None:
    """Publish a log message to the Redis pub/sub channel for a job."""
    try:
        _r.publish(f"plan:{job_id}", log)
    except Exception:
        pass