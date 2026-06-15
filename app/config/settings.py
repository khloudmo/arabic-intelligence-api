from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    environment: Literal["development", "production"] = "development"
    api_v1_prefix: str = "/api/v1"
    project_name: str = "Arabic Intelligence API"
    debug: bool = True
    cache_ttl: int = 300
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    secret_key: str = "supersecretkeyforjwttokengeneration"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
