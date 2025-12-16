"""Submission API schemas."""
from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime
from enum import Enum


class SubmissionStatusEnum(str, Enum):
    """Submission status values."""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


class SubmissionCreate(BaseModel):
    """Schema for creating a new submission."""
    repository_id: str
    submission_url: str  # GitHub clone URL
    branch: str = "main"
    commit_sha: Optional[str] = None

    @validator("submission_url")
    def validate_url(cls, v: str) -> str:
        if not v.startswith(("https://", "git@")):
            raise ValueError("Must be a valid git clone URL")
        return v


class SubmissionResponse(BaseModel):
    """Schema for submission response data."""
    id: str
    user_id: str
    repository_id: str
    status: SubmissionStatusEnum
    submitted_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    score: Optional[float]
    passed_tests: Optional[int]
    total_tests: Optional[int]
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SubmissionListResponse(BaseModel):
    """Schema for listing multiple submissions."""
    total: int
    submissions: list[SubmissionResponse]
