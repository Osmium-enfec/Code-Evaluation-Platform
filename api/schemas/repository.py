"""Repository API schemas."""
from pydantic import BaseModel, validator, HttpUrl
from typing import Optional
from datetime import datetime


class RepositoryCreate(BaseModel):
    """Schema for creating a new repository configuration."""
    github_url: str
    default_branch: str = "main"
    test_command: str = "pytest -v --tb=short"
    timeout_seconds: int = 300
    max_memory_mb: int = 1024
    description: Optional[str] = None

    @validator("github_url")
    def validate_github_url(cls, v: str) -> str:
        if not v.startswith(("https://github.com/", "git@github.com:")):
            raise ValueError("Must be a valid GitHub URL")
        return v

    @validator("timeout_seconds")
    def validate_timeout(cls, v: int) -> int:
        if v < 30 or v > 3600:
            raise ValueError("Timeout must be between 30 and 3600 seconds")
        return v


class RepositoryResponse(BaseModel):
    """Schema for repository response data."""
    id: str
    github_url: str
    default_branch: str
    test_command: str
    timeout_seconds: int
    max_memory_mb: int
    description: Optional[str]
    is_active: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
