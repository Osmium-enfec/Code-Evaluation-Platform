"""Result API schemas."""
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ResultResponse(BaseModel):
    """Schema for result response data."""
    id: str
    submission_id: str
    stdout: Optional[str]
    stderr: Optional[str]
    exit_code: Optional[str]
    test_results: Optional[dict[str, Any]]
    feedback: Optional[str]
    execution_time_seconds: Optional[str]
    logs_url: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
