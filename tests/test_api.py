"""Tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_user(client: TestClient):
    """Test user creation."""
    response = client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "github_username": "testuser",
            "is_instructor": False,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert "id" in data


def test_create_user_duplicate_username(client: TestClient):
    """Test creating user with duplicate username."""
    # Create first user
    client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test1@example.com",
        },
    )

    # Try to create duplicate
    response = client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test2@example.com",
        },
    )
    assert response.status_code == 409


def test_get_user(client: TestClient):
    """Test retrieving user."""
    # Create user
    create_response = client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test@example.com",
        },
    )
    user_id = create_response.json()["id"]

    # Get user
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_get_nonexistent_user(client: TestClient):
    """Test getting non-existent user."""
    response = client.get("/users/nonexistent-id")
    assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
