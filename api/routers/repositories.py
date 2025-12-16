"""Repository management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.schemas import RepositoryCreate, RepositoryResponse
from api.dependencies import get_db
from core.models import Repository, User

router = APIRouter(prefix="/repositories", tags=["repositories"])


@router.post("", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
async def create_repository(
    repo_data: RepositoryCreate,
    user_id: str,
    db: Session = Depends(get_db),
) -> RepositoryResponse:
    """
    Create a new repository configuration.

    Args:
        repo_data: Repository creation schema
        user_id: ID of user creating the repository
        db: Database session

    Returns:
        Created repository data
    """
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Check if repository already exists
    existing = db.query(Repository).filter(
        Repository.github_url == repo_data.github_url
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Repository already configured",
        )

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

    # Create repository record
    repository = Repository(
        owner_id=user_id,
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
