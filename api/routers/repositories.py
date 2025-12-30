"""Repository management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
import os
import tempfile
import subprocess

from api.schemas import RepositoryCreate, RepositoryResponse
from api.dependencies import get_db
from core.models import Repository, User

router = APIRouter(prefix="/repositories", tags=["repositories"])


@router.get("/test-files", response_model=List[str])
async def get_test_files(
    url: str = Query(..., description="GitHub repository URL"),
) -> List[str]:
    """
    Get all test files from a repository.
    
    Discovers test_*.py files in the repository structure, particularly
    looking for test files in nested directories like episodes/Episode*/Assessment*/test_*.py

    Args:
        url: GitHub repository URL

    Returns:
        List of relative paths to test files
    """
    test_files = []
    
    # Create a temporary directory for cloning
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            # Clone the repository
            result = subprocess.run(
                ["git", "clone", "--depth", "1", url, temp_dir],
                capture_output=True,
                timeout=30,
                text=True
            )
            
            if result.returncode != 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Failed to clone repository: {result.stderr}"
                )
            
            # Walk through the repository and find test files
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    # Look for test_*.py files
                    if file.startswith("test_") and file.endswith(".py"):
                        # Get relative path from temp_dir
                        full_path = os.path.join(root, file)
                        rel_path = os.path.relpath(full_path, temp_dir)
                        test_files.append(rel_path)
            
            if not test_files:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No test files found in repository"
                )
            
            # Sort for consistent ordering
            test_files.sort()
            return test_files
            
        except subprocess.TimeoutExpired:
            raise HTTPException(
                status_code=status.HTTP_408_REQUEST_TIMEOUT,
                detail="Repository clone timeout"
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error processing repository: {str(e)}"
            )


@router.get("", response_model=List[RepositoryResponse])
async def list_repositories(
    db: Session = Depends(get_db),
) -> List[RepositoryResponse]:
    """
    Get all repositories.

    Args:
        db: Database session

    Returns:
        List of all repositories
    """
    repositories = db.query(Repository).all()
    return repositories


@router.post("", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
async def create_repository(
    repo_data: RepositoryCreate,
    db: Session = Depends(get_db),
) -> RepositoryResponse:
    """
    Create a new repository configuration.

    Args:
        repo_data: Repository creation schema
        db: Database session

    Returns:
        Created repository data
    """
    # Ensure anonymous user exists
    anonymous_user = db.query(User).filter(User.id == "anonymous").first()
    if not anonymous_user:
        anonymous_user = User(
            id="anonymous",
            username="anonymous",
            email="anonymous@example.com",
            is_instructor=False
        )
        db.add(anonymous_user)
        db.commit()
    
    # Check if repository already exists
    existing = db.query(Repository).filter(
        Repository.github_url == repo_data.github_url
    ).first()

    if existing:
        return existing

    # Parse GitHub URL
    from core.github import GitHubClient
    client = GitHubClient("")
    parsed = client.parse_github_url(repo_data.github_url)

    if not parsed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid GitHub URL format",
        )

    owner, repo_name = parsed

    # Create repository record with a default owner (no user_id)
    repository = Repository(
        owner_id="anonymous",
        github_owner=owner,
        github_repo=repo_name,
        github_url=repo_data.github_url,
        default_branch=repo_data.default_branch,
        test_command=repo_data.test_command,
        timeout_seconds=repo_data.timeout_seconds,
        max_memory_mb=repo_data.max_memory_mb,
        description=repo_data.description,
    )

    db.add(repository)
    db.commit()
    db.refresh(repository)

    return repository


@router.get("/{repo_id}", response_model=RepositoryResponse)
async def get_repository(
    repo_id: str,
    db: Session = Depends(get_db),
) -> RepositoryResponse:
    """
    Get repository by ID.

    Args:
        repo_id: Repository ID
        db: Database session

    Returns:
        Repository data
    """
    repository = db.query(Repository).filter(Repository.id == repo_id).first()

    if not repository:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found",
        )

    return repository
