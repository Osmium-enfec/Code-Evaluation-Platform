"""Submission model for tracking code submissions and their evaluation status."""
from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey, Float, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum as PyEnum
import uuid

from core.db import Base


class SubmissionStatus(PyEnum):
    """Status states for submissions throughout their lifecycle."""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


class Submission(Base):
    """
    Represents a code submission for evaluation.

    Tracks the submission status, timing, and links to results.
    """
    __tablename__ = "submissions"

    id = Column(String(36), primary_key=True,
                default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey(
        "users.id"), nullable=False, index=True)
    repository_id = Column(String(36), ForeignKey(
        "repositories.id"), nullable=False, index=True)
    # GitHub clone URL or branch
    submission_url = Column(String(255), nullable=False)
    branch = Column(String(255), default="main")
    commit_sha = Column(String(40), nullable=True)  # Git commit hash
    test_files = Column(JSON, nullable=True)  # List of specific test files to run
    status = Column(Enum(SubmissionStatus),
                    default=SubmissionStatus.QUEUED, index=True)

    # Timing
    submitted_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    # Results (denormalized for quick retrieval)
    score = Column(Float, nullable=True)  # 0-100
    passed_tests = Column(Integer, nullable=True)
    total_tests = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)  # Error message if failed

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="submissions")
    repository = relationship("Repository", back_populates="submissions")
    result = relationship("Result", back_populates="submission",
                          uselist=False, cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Submission(id={self.id}, status={self.status}, score={self.score})>"
