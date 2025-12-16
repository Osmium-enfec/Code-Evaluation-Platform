"""Utility functions for logging, validation, and common operations."""
import logging
import re
from typing import Optional

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


def get_logger(name: str) -> logging.Logger:
    """Get configured logger instance."""
    return logging.getLogger(name)


def validate_github_url(url: str) -> bool:
    """
    Validate GitHub repository URL format.

    Args:
        url: URL to validate

    Returns:
        True if valid GitHub URL
    """
    github_patterns = [
        r"^https://github\.com/[\w-]+/[\w.-]+(/\.git)?/?$",
        r"^git@github\.com:[\w-]+/[\w.-]+(/)?\.git$",
    ]
    return any(re.match(pattern, url) for pattern in github_patterns)


def sanitize_command(command: str) -> str:
    """
    Sanitize test command to prevent injection.

    Args:
        command: Command string to sanitize

    Returns:
        Sanitized command
    """
    # Remove potentially dangerous characters
    dangerous_chars = ["$", "`", "&", "|", ";", ">", "<", "(", ")", "{", "}"]
    result = command
    for char in dangerous_chars:
        result = result.replace(char, "")
    return result.strip()


def truncate_string(s: str, max_length: int = 1000) -> str:
    """
    Truncate string to maximum length with ellipsis.

    Args:
        s: String to truncate
        max_length: Maximum length

    Returns:
        Truncated string
    """
    if len(s) <= max_length:
        return s
    return s[: max_length - 3] + "..."
