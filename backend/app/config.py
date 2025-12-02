# Configuration management
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5433/visaguard"
    JWT_SECRET: str = "localdevsecret"
    S3_KEY: str = "minio"
    S3_SECRET: str = "minio123"
    S3_ENDPOINT: str = "http://localhost:9000"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()
