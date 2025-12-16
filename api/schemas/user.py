"""User API schemas."""
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    username: str
    email: EmailStr
    github_username: Optional[str] = None
    is_instructor: bool = False

    @validator("username")
    def username_valid(cls, v: str) -> str:
        if len(v) < 3 or len(v) > 50:
            raise ValueError("Username must be between 3 and 50 characters")
        return v


class UserResponse(BaseModel):
    """Schema for user response data."""
    id: str
    username: str
    email: str
    github_username: Optional[str]
    is_instructor: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
