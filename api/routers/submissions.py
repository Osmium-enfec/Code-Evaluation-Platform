"""Submission evaluation endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import asyncio
import logging
from typing import List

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
logger = logging.getLogger(__name__)


@router.get("", response_model=List[SubmissionResponse])
async def list_submissions(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
) -> List[SubmissionResponse]:
    """
    Get all submissions.

    Args:
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        db: Database session

    Returns:
        List of all submissions
    """
    submissions = db.query(Submission).order_by(
        Submission.submitted_at.desc()
    ).offset(skip).limit(limit).all()
    return submissions


@router.post("", response_model=SubmissionResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_submission(
    submission_data: SubmissionCreate,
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
        db: Database session
        settings: Application settings

    Returns:
        Created submission data (status=QUEUED)
    """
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
        user_id="anonymous",
        repository_id=submission_data.repository_id,
        submission_url=submission_data.submission_url,
        branch=submission_data.branch,
        commit_sha=submission_data.commit_sha,
        test_files=submission_data.test_files,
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

    Returns current status, score, metadata, and test results if available.

    Args:
        submission_id: Submission ID
        db: Database session

    Returns:
        Submission data with test results
    """
    import json
    
    submission = db.query(Submission).filter(
        Submission.id == submission_id
    ).first()

    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found",
        )

    # Fetch related result if available
    result = db.query(Result).filter(
        Result.submission_id == submission_id
    ).first()

    # Build response with test results
    response_data = {
        "id": submission.id,
        "user_id": submission.user_id,
        "repository_id": submission.repository_id,
        "status": submission.status,
        "submitted_at": submission.submitted_at,
        "started_at": submission.started_at,
        "completed_at": submission.completed_at,
        "score": submission.score,
        "passed_tests": submission.passed_tests,
        "total_tests": submission.total_tests,
        "error_message": submission.error_message,
        "created_at": submission.created_at,
        "updated_at": submission.updated_at,
        "test_results": None,
        "stdout": None,
        "stderr": None,
    }

    # Add result data if available
    if result:
        response_data["stdout"] = result.stdout
        response_data["stderr"] = result.stderr
        
        # Parse test_results from result record
        if result.test_results:
            try:
                # Parse JSON if it's a string
                test_data = json.loads(result.test_results) if isinstance(result.test_results, str) else result.test_results
                
                test_list = []
                
                # Handle different formats
                if isinstance(test_data, dict) and "tests" in test_data:
                    # Format: {"tests": [{"name": "...", "passed": bool, ...}, ...]}
                    for test in test_data["tests"]:
                        test_list.append({
                            "test_name": test.get("name", test.get("test_name", "Unknown")),
                            "passed": test.get("passed", False),
                            "error": test.get("error_message", None)
                        })
                elif isinstance(test_data, list):
                    # Already a list format
                    for test in test_data:
                        if isinstance(test, dict):
                            test_list.append({
                                "test_name": test.get("name", test.get("test_name", "Unknown")),
                                "passed": test.get("passed", False),
                                "error": test.get("error_message", test.get("error", None))
                            })
                
                if test_list:
                    response_data["test_results"] = test_list
                    
            except Exception as e:
                logger.debug(f"Failed to parse test_results: {e}")
                pass

    return SubmissionResponse(**response_data)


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
