"""Tests for core models."""
import pytest
from core.models import User, Submission, SubmissionStatus
from datetime import datetime


def test_user_creation(db):
    """Test creating a user."""
    user = User(
        username="testuser",
        email="test@example.com",
        github_username="testuser",
        is_instructor=False,
    )
    db.add(user)
    db.commit()

    fetched = db.query(User).filter(User.username == "testuser").first()
    assert fetched is not None
    assert fetched.email == "test@example.com"


def test_user_unique_constraints(db):
    """Test username and email uniqueness."""
    user1 = User(
        username="testuser",
        email="test1@example.com",
    )
    db.add(user1)
    db.commit()

    # Try to create duplicate username
    user2 = User(
        username="testuser",
        email="test2@example.com",
    )
    db.add(user2)

    with pytest.raises(Exception):  # Will raise IntegrityError
        db.commit()


def test_submission_status_enum():
    """Test submission status enum."""
    assert SubmissionStatus.QUEUED.value == "queued"
    assert SubmissionStatus.RUNNING.value == "running"
    assert SubmissionStatus.COMPLETED.value == "completed"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
