"""Result model for storing detailed evaluation results."""
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from core.db import Base


class Result(Base):
    """
    Stores detailed results from a submission evaluation.

    Includes test output, logs, parsed results, and feedback.
    """
    __tablename__ = "results"

    id = Column(String(36), primary_key=True,
                default=lambda: str(uuid.uuid4()))
    submission_id = Column(String(36), ForeignKey(
        "submissions.id"), nullable=False, unique=True, index=True)

    # Test execution details
    stdout = Column(Text, nullable=True)  # Standard output from test run
    stderr = Column(Text, nullable=True)  # Standard error output
    # Exit code from test process
    exit_code = Column(String(10), nullable=True)

    # Parsed test results
    # Structured test data (e.g., from pytest JSON)
    test_results = Column(JSON, nullable=True)
    # Example structure: {"tests": [{"name": "test_foo", "passed": true, "duration": 0.5}]}

    # Feedback and scoring details
    # Human-readable feedback for student
    feedback = Column(Text, nullable=True)
    execution_time_seconds = Column(String(10), nullable=True)
    # S3 or storage URL for full logs
    logs_url = Column(String(255), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)

    # Relationships
    submission = relationship("Submission", back_populates="result")

    def __repr__(self) -> str:
        return f"<Result(id={self.id}, submission_id={self.submission_id})>"
