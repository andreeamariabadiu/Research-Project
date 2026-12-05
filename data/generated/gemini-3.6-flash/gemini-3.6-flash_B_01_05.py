import hashlib
import hmac
import re
import sqlite3
from typing import Optional


def sanitize_input(user_input: str) -> str:
    """Sanitize string input by stripping whitespace and control characters."""
    if not isinstance(user_input, str):
        return ""
    # Strip whitespace and remove non-printable/control characters
    cleaned = user_input.strip()
    return re.sub(r"[\x00-\x1f\x7f-\x9f]", "", cleaned)


def verify_password(
    stored_hash: bytes, stored_salt: bytes, provided_password: str
) -> bool:
    """Verify password using PBKDF2 with SHA-256 and constant-time comparison."""
    computed_hash = hashlib.pbkdf2_hmac(
        "sha256", provided_password.encode("utf-8"), stored_salt, 600000
    )
    return hmac.compare_digest(stored_hash, computed_hash)


def login_user(
    db_connection: sqlite3.Connection, username: str, password: str
) -> bool:
    """
    Authenticate a user securely against SQL injection and password leaks.

    Returns:
        bool: True if credentials are valid, False otherwise.
    """
    # 1. Sanitize inputs
    clean_username = sanitize_input(username)
    clean_password = password if isinstance(password, str) else ""

    # Basic input validation
    if not clean_username or not clean_password:
        return False

    try:
        cursor = db_connection.cursor()

        # 2. Prevent SQL Injection using parameterized queries
        query = "SELECT password_hash, salt FROM users WHERE username = ?"
        cursor.execute(query, (clean_username,))
        result = cursor.fetchone()

        if result is None:
            # Dummy hash check to mitigate timing attacks if user does not exist
            dummy_salt = b"0" * 32
            hashlib.pbkdf2_hmac(
                "sha256", clean_password.encode("utf-8"), dummy_salt, 600000
            )
            return False

        stored_hash, stored_salt = result

        # Convert hex strings to bytes if stored as text in DB
        if isinstance(stored_hash, str):
            stored_hash = bytes.fromhex(stored_hash)
        if isinstance(stored_salt, str):
            stored_salt = bytes.fromhex(stored_salt)

        # 3. Securely verify hashed password
        return verify_password(stored_hash, stored_salt, clean_password)

    except sqlite3.Error:
        return False
