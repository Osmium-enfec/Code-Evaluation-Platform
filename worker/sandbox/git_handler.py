"""Git repository cloning utilities."""
import subprocess
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def clone_repository(
    clone_url: str,
    base_path: str,
    branch: str = "main",
) -> str:
    """
    Clone a GitHub repository into a temporary directory.

    Args:
        clone_url: Git clone URL (HTTPS or SSH)
        base_path: Base directory to clone into
        branch: Branch to check out

    Returns:
        Path to cloned repository

    Raises:
        subprocess.CalledProcessError: If git clone fails
    """
    try:
        # Create repository directory
        repo_dir = Path(base_path) / "repo"
        repo_dir.mkdir(parents=True, exist_ok=True)

        # Clone repository
        logger.info(f"Cloning repository: {clone_url}")
        subprocess.run(
            ["git", "clone", "--branch", branch, clone_url, str(repo_dir)],
            check=True,
            capture_output=True,
            timeout=60,
        )

        logger.info(f"Successfully cloned to {repo_dir}")
        return str(repo_dir)

    except subprocess.TimeoutExpired:
        logger.error("Repository clone timed out")
        raise RuntimeError("Git clone timeout")
    except subprocess.CalledProcessError as e:
        logger.error(f"Git clone failed: {e.stderr.decode()}")
        raise RuntimeError(f"Failed to clone repository: {e.stderr.decode()}")
