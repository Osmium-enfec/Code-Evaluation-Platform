"""Submission evaluation endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import asyncio

from api.schemas import (
    SubmissionCreate,
    SubmissionResponse,
    SubmissionListResponse,
    ResultResponse,
)
from api.dependencies import get_db
from api.config import get_settings
from core.models import Submission, SubmissionStatus, Repository, User, Result
from core.github import GitHubClient
from worker.celery import celery_app

router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("", response_model=SubmissionResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_submission(
    submission_data: SubmissionCreate,
    user_id: str,
    db: Session = Depends(get_db),
    settings=Depends(get_settings),
) -> SubmissionResponse:
    """
    Create and queue a new submission for evaluation.

    This endpoint:
    1. Validates the repository exists via GitHub API
    2. Creates a submission record with status=QUEUED
    3. Pushes a background job to Redis queue for processing

    Args:
        submission_data: Submission creation schema
        user_id: ID of user making the submission
        db: Database session
        settings: Application settings

    Returns:
        Created submission data (status=QUEUED)
    """
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Verify repository exists in our database
    repository = db.query(Repository).filter(
        Repository.id == submission_data.repository_id
    ).first()

    if not repository:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found",
        )

    # Validate that the submission URL is a GitHub repository
    client = GitHubClient(settings.github_api_token)
    parsed = client.parse_github_url(submission_data.submission_url)

    if not parsed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid GitHub URL format",
        )

    owner, repo_name = parsed

    # Check repository exists on GitHub (async)
    try:
        repo_exists = await asyncio.wait_for(
            client.repository_exists(owner, repo_name),
            timeout=10.0,
        )
        if not repo_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Repository not found on GitHub or not accessible",
            )
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="GitHub API timeout",
        )

    # Create submission record
    submission = Submission(
        user_id=user_id,
        repository_id=submission_data.repository_id,
        submission_url=submission_data.submission_url,
        branch=submission_data.branch,
        commit_sha=submission_data.commit_sha,
        status=SubmissionStatus.QUEUED,
    )

    db.add(submission)
    db.commit()
    db.refresh(submission)

    # Queue job for worker via Celery
    celery_app.send_task(
        'worker.celery.evaluate_submission',
        args=(str(submission.id),),
        queue='celery'
    )

    return submission


@router.get("/{submission_id}", response_model=SubmissionResponse)
async def get_submission(
    submission_id: str,
    db: Session = Depends(get_db),
) -> SubmissionResponse:
    """
    Get submission by ID.

    Returns current status, score, and metadata.

    Args:
        submission_id: Submission ID
        db: Database session

    Returns:
        Submission data
    """
    submission = db.query(Submission).filter(
        Submission.id == submission_id
    ).first()

    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found",
        )

    return submission


@router.get("/{submission_id}/result", response_model=ResultResponse)
async def get_submission_result(
    submission_id: str,
    db: Session = Depends(get_db),
) -> ResultResponse:
    """
    Get detailed result for a submission.

    Returns test output, logs, and feedback.

    Args:
        submission_id: Submission ID
        db: Database session

    Returns:
        Result data
    """
    submission = db.query(Submission).filter(
        Submission.id == submission_id
    ).first()

    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found",
        )

    result = db.query(Result).filter(
        Result.submission_id == submission_id
    ).first()

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Result not available yet",
        )

    return result


@router.get("/user/{user_id}", response_model=SubmissionListResponse)
async def list_user_submissions(
    user_id: str,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
) -> SubmissionListResponse:
    """
    List all submissions by a user.

    Args:
        user_id: User ID to filter by
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        db: Database session

    Returns:
        List of submissions and total count
    """
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    query = db.query(Submission).filter(Submission.user_id == user_id)
    total = query.count()

    submissions = query.order_by(
        Submission.submitted_at.desc()
    ).offset(skip).limit(limit).all()

    return SubmissionListResponse(
        total=total,
        submissions=submissions,
    )
