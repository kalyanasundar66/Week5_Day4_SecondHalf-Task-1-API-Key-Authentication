
import os

from contextlib import asynccontextmanager
from dotenv import load_dotenv

from fastapi import FastAPI, Depends

from app.auth import verify_api_key, hash_api_key

from app.database import (
    initialize_database,
    get_connection
)

from app.models import (
    ChatRequest,
    ChatResponse,
    HealthResponse
)


# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Initialize database and register two users.
    """

    initialize_database()

    users = {
        "arun": os.getenv("API_KEY_USER_1"),
        "kumar": os.getenv("API_KEY_USER_2")
    }

    with get_connection() as conn:

        for username, api_key in users.items():

            if not api_key:
                raise RuntimeError(
                    f"Missing API key for {username}"
                )

            key_hash = hash_api_key(api_key)

            conn.execute(
                """
                INSERT INTO users (
                    username,
                    api_key_hash
                )
                VALUES (?, ?)

                ON CONFLICT(username)
                DO UPDATE SET
                    api_key_hash = excluded.api_key_hash
                """,
                (username, key_hash)
            )

        conn.commit()

    print("Database initialized successfully!")
    print("Two API key users registered successfully!")

    yield


# Create FastAPI application
app = FastAPI(
    title="API Key Authentication",
    description="Secure API authentication using FastAPI and SQLite",
    version="1.0.0",
    lifespan=lifespan
)


# --------------------------------
# PUBLIC ROUTE
# --------------------------------

@app.get(
    "/health",
    response_model=HealthResponse
)
def health_check():

    return {
        "status": "healthy"
    }


# --------------------------------
# PROTECTED CHAT ROUTE
# --------------------------------

@app.post(
    "/chat",
    response_model=ChatResponse
)
def chat(
    request: ChatRequest,
    user: dict = Depends(verify_api_key)
):

    return {
        "username": user["username"],
        "message": request.message,
        "response": (
            f"Hello {user['username']}, "
            "your API key authentication was successful!"
        )
    }


# --------------------------------
# PROTECTED PROFILE ROUTE
# --------------------------------

@app.get("/chat/profile")
def profile(
    user: dict = Depends(verify_api_key)
):

    return {
        "username": user["username"],
        "request_count": user["request_count"]
    }
