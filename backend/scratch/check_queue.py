
import os
import redis
from dotenv import load_dotenv

load_dotenv()

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
r = redis.from_url(redis_url)

print(f"Queue 'celery' length: {r.llen('celery')}")
# List some tasks if any
tasks = r.lrange('celery', 0, 5)
for i, t in enumerate(tasks):
    print(f"Task {i}: {t}")
