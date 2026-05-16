from slowapi import Limiter
from slowapi.util import get_remote_address
from app.config import get_settings

limiter = Limiter(key_func=get_remote_address)


def get_rate_limit_string() -> str:
    """Return rate limit string derived from settings."""
    return f"{get_settings().rate_limit_requests_per_minute}/minute"