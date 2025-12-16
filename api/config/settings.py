"""API configuration and environment settings."""
import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration from environment variables."""

    # Application
    app_name: str = "Code Evaluation Platform"
    app_version: str = "0.1.0"
    environment: str = os.getenv("ENVIRONMENT", "development")
    debug: bool = environment == "development"

    # Database
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/code_eval"
    )

    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # GitHub API
    github_api_token: str = os.getenv("GITHUB_API_TOKEN", "")
    github_api_url: str = "https://api.github.com"

    # Worker
    celery_broker_url: str = redis_url
    celery_result_backend: str = redis_url

    # Sandbox
    sandbox_image: str = os.getenv("SANDBOX_IMAGE", "code-eval-sandbox:latest")
    sandbox_timeout_default: int = 300
    sandbox_memory_limit_mb: int = 1024

    # S3 / Object Storage
    s3_endpoint: str = os.getenv("S3_ENDPOINT", "http://localhost:9000")
    s3_bucket: str = os.getenv("S3_BUCKET", "code-eval-results")
    s3_access_key: str = os.getenv("S3_ACCESS_KEY", "minioadmin")
    s3_secret_key: str = os.getenv("S3_SECRET_KEY", "minioadmin")

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
