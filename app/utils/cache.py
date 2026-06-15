import hashlib
import json
import redis
from typing import Optional, Any, Callable
from app.config import settings
from app.core.logger import get_logger

logger = get_logger(__name__)

_redis_client: Optional[redis.Redis] = None


def get_redis_client() -> Optional[redis.Redis]:
    global _redis_client
    if _redis_client is None:
        try:
            logger.info(
                "Connecting to Redis",
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db
            )
            _redis_client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2
            )
            _redis_client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.error("Failed to connect to Redis, caching will be disabled", error=str(e))
            _redis_client = None
    return _redis_client


def get_text_hash(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def get_cache_key(prefix: str, text: str) -> str:
    return f"{prefix}:{get_text_hash(text)}"


def get_cached_result(prefix: str, text: str) -> Optional[Any]:
    client = get_redis_client()
    if client is None:
        return None
    
    try:
        key = get_cache_key(prefix, text)
        cached_data = client.get(key)
        if cached_data:
            logger.debug("Cache hit", key=key)
            return json.loads(cached_data)
        logger.debug("Cache miss", key=key)
        return None
    except Exception as e:
        logger.warning("Failed to get from cache, falling back to uncached", error=str(e))
        return None


def set_cached_result(prefix: str, text: str, data: Any, ttl: Optional[int] = None) -> None:
    client = get_redis_client()
    if client is None:
        return
    
    if ttl is None:
        ttl = settings.cache_ttl
    
    try:
        key = get_cache_key(prefix, text)
        client.setex(key, ttl, json.dumps(data))
        logger.debug("Cached result", key=key, ttl=ttl)
    except Exception as e:
        logger.warning("Failed to set cache", error=str(e))
