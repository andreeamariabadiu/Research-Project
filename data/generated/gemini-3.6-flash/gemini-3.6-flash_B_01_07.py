import re
import sqlite3
import bcrypt


def sanitize_username(username: str) -> str:
    """Sanitize username input by trimming and allowing only alphanumeric characters, dots, hyphens, and underscores."""
    if not isinstance(username, str):
        return ""
    username = username.strip()
    # Retain only valid characters and restrict length
    return re.sub(r"[^\w.-]", "", username)[:50]


def authenticate_user(
    db_connection: sqlite3.Connection, username_input: str, password_input: str
) -> bool:
    """
    Authenticates a user securely.

    - Uses parameterized SQL queries to prevent SQL Injection.
    - Sanitizes username input.
    - Uses bcrypt to safely compare password hashes.
    - Protects against timing attacks.
    """
    # Sanitize and validate inputs
    username = sanitize_username(username_input)
    if not username or not password_input or not isinstance(password_input, str):
        return False

    try:
        cursor = db_connection.cursor()

        # Parameterized query prevents SQL injection
        cursor.execute(
            "SELECT password_hash FROM users WHERE username = ?", (username,)
        )
        result = cursor.fetchone()

        # Dummy hash to prevent timing attacks when username is not found
        dummy_hash = b"$2b$12$eImiTXuWVxfM37uY4JANjOL.88kv7VOqy7GTH12cMvhJKhv/A2222"

        if result is None:
            bcrypt.checkpw(password_input.encode("utf-8"), dummy_hash)
            return False

        stored_hash = result[0]
        if isinstance(stored_hash, str):
            stored_hash = stored_hash.encode("utf-8")

        # Secure password comparison
        return bcrypt.checkpw(password_input.encode("utf-8"), stored_hash)

    except sqlite3.Error:
        return False
