
import os
import redis
from dotenv import load_dotenv

load_dotenv()

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
print(f"Connecting to Redis: {redis_url}")

try:
    r = redis.from_url(redis_url)
    print(f"Success: {r.ping()}")
except Exception as e:
    print(f"Error: {e}")
