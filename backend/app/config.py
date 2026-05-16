import os
import hashlib
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    google_api_key: str = ""
    redis_url: str = "redis://localhost:6379/0"
    database_url: str = Field(..., description="PostgreSQL connection string — must be set via DATABASE_URL env var")
    cors_origins: str = "http://localhost:5173"
    tavily_api_key: str = ""
    chroma_db_path: str = "./chroma_db"
    anonymized_telemetry: str = "False"
    cost_limit_usd: float = 0.10
    max_critique_retries: int = 2

    rate_limit_requests_per_minute: int = 10

    class Config:
        env_file = str(Path(__file__).parent.parent / ".env")


@lru_cache()
def get_settings() -> Settings:
    return Settings()


def hash_ip(ip: str) -> str:
    return hashlib.sha256(ip.encode()).hexdigest()[:16]