
import os
import sqlite3

from pathlib import Path
from dotenv import load_dotenv


# Load environment variables
load_dotenv()

DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    "data/api_keys.db"
)


def get_connection():
    """Create and return a SQLite connection."""

    db_path = Path(DATABASE_PATH)

    db_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create users table."""

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                api_key_hash TEXT NOT NULL UNIQUE,
                request_count INTEGER NOT NULL DEFAULT 0
            )
        """)

        conn.commit()


def find_user_by_key_hash(key_hash: str):
    """Find user using hashed API key."""

    with get_connection() as conn:

        user = conn.execute(
            """
            SELECT id, username, api_key_hash, request_count
            FROM users
            WHERE api_key_hash = ?
            """,
            (key_hash,)
        ).fetchone()

    return user


def increment_request_count(user_id: int):
    """Increment authenticated user's request count."""

    with get_connection() as conn:

        conn.execute(
            """
            UPDATE users
            SET request_count = request_count + 1
            WHERE id = ?
            """,
            (user_id,)
        )

        conn.commit()


def get_request_count(username: str):
    """Get user's total request count."""

    with get_connection() as conn:

        result = conn.execute(
            """
            SELECT request_count
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

    return result["request_count"] if result else None
