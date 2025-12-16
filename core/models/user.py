"""User model for tracking platform users."""
from sqlalchemy import Column, String, DateTime, Integer, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from core.db import Base


class User(Base):
    """
    Represents a user on the platform.

    Can be a student submitting work or an instructor managing assignments.
    """
    __tablename__ = "users"

    id = Column(String(36), primary_key=True,
                default=lambda: str(uuid.uuid4()))
    username = Column(String(255), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    github_username = Column(String(255), nullable=True, unique=True)
    # Encrypted in production
    github_token = Column(String(255), nullable=True)
    is_instructor = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)

    # Relationships
    submissions = relationship(
        "Submission", back_populates="user", cascade="all, delete-orphan")
    repositories = relationship(
        "Repository", back_populates="created_by", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username}, email={self.email})>"
