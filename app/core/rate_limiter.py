from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from limits.storage import RedisStorage
from limits.strategies import FixedWindowRateLimiter
from app.config import settings
from app.core import get_logger

logger = get_logger(__name__)

try:
    # Try to use Redis as storage backend
    storage = RedisStorage(f"redis://{settings.redis_host}:{settings.redis_port}")
    strategy = FixedWindowRateLimiter(storage)
    limiter = Limiter(
        key_func=get_remote_address,
        strategy=strategy,
        storage_uri=f"redis://{settings.redis_host}:{settings.redis_port}",
        default_limits=["10/minute"]
    )
    logger.info("Rate limiter initialized with Redis storage")
except Exception as e:
    # Fallback to in-memory storage if Redis is unavailable
    logger.warning(
        "Failed to connect to Redis, using in-memory storage for rate limiting",
        error=str(e)
    )
    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=["10/minute"]
    )

__all__ = ["limiter", "RateLimitExceeded", "SlowAPIMiddleware"]
