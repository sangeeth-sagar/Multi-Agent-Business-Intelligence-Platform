
import os
import redis
import json
from dotenv import load_dotenv

load_dotenv()

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
r = redis.from_url(redis_url)

print(f"Queue 'celery' length: {r.llen('celery')}")
tasks = r.lrange('celery', 0, 5)
for i, t in enumerate(tasks):
    try:
        data = json.loads(t)
        # Celery task message format: headers, properties, body
        # The body is base64 encoded by default in some versions, but here it might be json
        print(f"Task {i}: {data.get('headers', {}).get('task')}")
    except Exception as e:
        print(f"Task {i} error: {e}")
        print(f"Raw data: {t[:100]}...")
