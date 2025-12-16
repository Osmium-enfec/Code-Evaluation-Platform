"""Tests for utility functions."""
import pytest
from core.utils import validate_github_url, sanitize_command, truncate_string


def test_validate_github_url_https():
    """Test HTTPS GitHub URL validation."""
    assert validate_github_url("https://github.com/owner/repo")
    assert validate_github_url("https://github.com/owner/repo.git")


def test_validate_github_url_ssh():
    """Test SSH GitHub URL validation."""
    assert validate_github_url("git@github.com:owner/repo.git")


def test_validate_github_url_invalid():
    """Test invalid URLs."""
    assert not validate_github_url("https://gitlab.com/owner/repo")
    assert not validate_github_url("invalid-url")


def test_sanitize_command():
    """Test command sanitization."""
    dirty = "pytest && rm -rf /"
    clean = sanitize_command(dirty)
    assert "&" not in clean
    assert "|" not in clean


def test_truncate_string():
    """Test string truncation."""
    long_string = "x" * 1000
    truncated = truncate_string(long_string, max_length=100)
    assert len(truncated) <= 100
    assert truncated.endswith("...")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
