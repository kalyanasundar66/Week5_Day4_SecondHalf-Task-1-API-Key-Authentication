import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient

from app.main import app

load_dotenv()

USER_1_KEY = os.environ["API_KEY_USER_1"]
USER_2_KEY = os.environ["API_KEY_USER_2"]

@pytest.fixture
def client():
    """
    Create a FastAPI test client.
    """

    with TestClient(app) as test_client:
        yield test_client


# TEST 1: Public health endpoint
def test_health_is_public(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy"
    }


# TEST 2: Missing API key
def test_missing_api_key_returns_401(client):

    response = client.post(
        "/chat",
        json={
            "message": "Hello"
        }
    )

    assert response.status_code == 401

    assert response.json() == {
        "detail": "API key is missing"
    }


# TEST 3: Invalid API key
def test_invalid_api_key_returns_403(client):

    response = client.post(
        "/chat",
        headers={
            "x-api-key": "wrong-api-key-12345"
        },
        json={
            "message": "Hello"
        }
    )

    assert response.status_code == 403

    assert response.json() == {
        "detail": "Invalid API key"
    }


# TEST 4: Valid API key - User 1
def test_valid_api_key_returns_200(client):

    response = client.post(
        "/chat",
        headers={
            "x-api-key": USER_1_KEY
        },
        json={
            "message": "Hello"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["username"] == "arun"

    assert data["message"] == "Hello"

    assert "authentication was successful" in (
        data["response"]
    )


# TEST 5: Valid API key - User 2
def test_second_user_authentication(client):

    response = client.post(
        "/chat",
        headers={
            "x-api-key": USER_2_KEY
        },
        json={
            "message": "Hello"
        }
    )

    assert response.status_code == 200

    assert response.json()["username"] == "kumar"


# TEST 6: Request counter increments
def test_request_counter_increments(client):

    headers = {
        "x-api-key": USER_1_KEY
    }

    # First authenticated request
    first_response = client.get(
        "/chat/profile",
        headers=headers
    )

    assert first_response.status_code == 200

    first_count = first_response.json()["request_count"]

    # Second authenticated request
    second_response = client.get(
        "/chat/profile",
        headers=headers
    )

    assert second_response.status_code == 200

    second_count = second_response.json()["request_count"]

    # Verify counter increased by one
    assert second_count == first_count + 1

    assert second_response.json()["username"] == "arun"


def test_non_ascii_api_key_returns_403(client):
    response = client.post(
        "/chat",
        headers={"x-api-key": b"cl\xe9-invalide-\xe9"},
        json={"message": "Hello"}
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Invalid API key"}
