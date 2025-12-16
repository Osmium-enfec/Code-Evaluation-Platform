"""GitHub API integration utilities."""
import httpx
import logging
from typing import Optional
from urllib.parse import urljoin

logger = logging.getLogger(__name__)


class GitHubClient:
    """
    Client for GitHub REST API operations.

    Validates repository existence and retrieves repository metadata.
    """

    def __init__(self, api_token: str, api_url: str = "https://api.github.com"):
        """
        Initialize GitHub client.

        Args:
            api_token: GitHub API token for authentication
            api_url: GitHub API base URL
        """
        self.api_token = api_token
        self.api_url = api_url
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "Authorization": f"token {api_token}" if api_token else "",
        }

    def parse_github_url(self, url: str) -> tuple[str, str] | None:
        """
        Parse GitHub URL into owner and repo.

        Args:
            url: GitHub repository URL (https or git format)

        Returns:
            Tuple of (owner, repo) or None if invalid
        """
        # Handle HTTPS URLs: https://github.com/owner/repo[.git]
        if url.startswith("https://github.com/"):
            path = url.replace("https://github.com/", "").rstrip("/")
            if path.endswith(".git"):
                path = path[:-4]
            parts = path.split("/")
            if len(parts) >= 2:
                return parts[0], parts[1]

        # Handle SSH URLs: git@github.com:owner/repo[.git]
        if url.startswith("git@github.com:"):
            path = url.replace("git@github.com:", "").rstrip("/")
            if path.endswith(".git"):
                path = path[:-4]
            parts = path.split("/")
            if len(parts) >= 2:
                return parts[0], parts[1]

        return None

    async def repository_exists(self, owner: str, repo: str) -> bool:
        """
        Check if a GitHub repository exists and is accessible.

        Args:
            owner: Repository owner (username or organization)
            repo: Repository name

        Returns:
            True if repository exists and is accessible, False otherwise
        """
        try:
            url = urljoin(self.api_url, f"/repos/{owner}/{repo}")
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=self.headers, timeout=10.0)
                if response.status_code == 200:
                    return True
                elif response.status_code == 404:
                    logger.warning(f"Repository not found: {owner}/{repo}")
                    return False
                else:
                    logger.error(f"GitHub API error: {response.status_code}")
                    return False
        except httpx.RequestError as e:
            logger.error(f"Failed to check repository: {e}")
            return False

    async def get_repository_info(self, owner: str, repo: str) -> dict | None:
        """
        Retrieve repository metadata from GitHub.

        Args:
            owner: Repository owner
            repo: Repository name

        Returns:
            Repository metadata dict or None if not found
        """
        try:
            url = urljoin(self.api_url, f"/repos/{owner}/{repo}")
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=self.headers, timeout=10.0)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "owner": data["owner"]["login"],
                        "repo": data["name"],
                        "url": data["html_url"],
                        "clone_url": data["clone_url"],
                        "default_branch": data["default_branch"],
                        "description": data["description"],
                        "is_private": data["private"],
                    }
                return None
        except Exception as e:
            logger.error(f"Failed to get repository info: {e}")
            return None
