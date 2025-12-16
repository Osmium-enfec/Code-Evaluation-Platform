"""Repository model for tracking GitHub repositories."""
from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from core.db import Base


class Repository(Base):
    """
    Represents a GitHub repository used in the assignment.

    Contains metadata about the repository including its URL,
    test configuration, and scoring criteria.
    """
    __tablename__ = "repositories"

    id = Column(String(36), primary_key=True,
                default=lambda: str(uuid.uuid4()))
    owner_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    github_owner = Column(String(255), nullable=False)  # GitHub username/org
    github_repo = Column(String(255), nullable=False)  # Repository name
    github_url = Column(String(255), unique=True, nullable=False, index=True)
    default_branch = Column(String(255), default="main")
    test_command = Column(String(500), default="pytest -v --tb=short")
    timeout_seconds = Column(Integer, default=300)  # 5 minutes default
    max_memory_mb = Column(Integer, default=1024)  # 1GB default
    description = Column(Text, nullable=True)
    # Can be used for new submissions
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow,
                        onupdate=datetime.utcnow)

    # Relationships
    created_by = relationship("User", back_populates="repositories")
    submissions = relationship(
        "Submission", back_populates="repository", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Repository(id={self.id}, url={self.github_url})>"
