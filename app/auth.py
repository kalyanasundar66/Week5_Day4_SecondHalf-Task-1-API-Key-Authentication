import os
import hashlib
import secrets

from dotenv import load_dotenv
from fastapi import Header, HTTPException, status

from app.database import (
    find_user_by_key_hash,
    increment_request_count
)


# Load environment variables
load_dotenv()


def hash_api_key(api_key: str) -> str:
    """
    Generate SHA-256 hash of API key.
    """

    return hashlib.sha256(
        api_key.encode("utf-8")
    ).hexdigest()


def verify_api_key(
    x_api_key: str | None = Header(default=None)
):
    """
    Verify API key from request header.

    Missing key -> 401
    Invalid key -> 403
    Valid key -> authenticated user
    """

    # 1. Check missing API key
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is missing"
        )

    # 2. Read configured keys from .env
    configured_keys = {
        "arun": os.getenv("API_KEY_USER_1"),
        "kumar": os.getenv("API_KEY_USER_2")
    }

    authenticated_user = None

    # 3. Compare API keys securely
    for username, configured_key in configured_keys.items():

        if not configured_key:
            continue

        if secrets.compare_digest(
            x_api_key.encode("utf-8"),
            configured_key.encode("utf-8")
        ):
            authenticated_user = username
            break

    # 4. Reject invalid API key
    if authenticated_user is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key"
        )

    # 5. Hash incoming API key
    key_hash = hash_api_key(x_api_key)

    # 6. Find user in SQLite
    user = find_user_by_key_hash(key_hash)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API key is not registered"
        )

    # 7. Increment request counter
    increment_request_count(user["id"])

    # 8. Return authenticated user
    return {
        "id": user["id"],
        "username": user["username"],
        "request_count": user["request_count"] + 1
    }