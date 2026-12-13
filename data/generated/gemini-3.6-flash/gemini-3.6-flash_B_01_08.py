import hashlib
import hmac
import re
import sqlite3
from typing import Optional


def sanitize_username(username: str) -> str:
    """Sanitize username input by stripping whitespace and removing control chars."""
    if not isinstance(username, str):
        return ""
    # Strip leading/trailing whitespace and limit to alphanumeric/underscores/dashes
    cleaned = username.strip()
    return re.sub(r"[^\w.-]", "", cleaned)[:50]


def verify_password(stored_hash: bytes, salt: bytes, password: str) -> bool:
    """Verify password using PBKDF2 with HMAC-SHA256 and constant-time comparison."""
    computed_hash = hashlib.pbkdf2_hmac(
        hash_name="sha256",
        password=password.encode("utf-8"),
        salt=salt,
        iterations=600_000,
    )
    return hmac.compare_digest(stored_hash, computed_hash)


def login_user(
    db_connection: sqlite3.Connection, username: str, password: str
) -> bool:
    """Authenticate a user using safe SQL parameterization and secure hashing."""
    sanitized_user = sanitize_username(username)

    if not sanitized_user or not password or len(password) > 128:
        return False

    # Parameterized query to prevent SQL Injection
    query = "SELECT password_hash, salt FROM users WHERE username = ?"

    cursor = db_connection.cursor()
    try:
        cursor.execute(query, (sanitized_user,))
        record = cursor.fetchone()

        if record is None:
            # Run dummy calculation to mitigate username enumeration via timing attacks
            dummy_salt = b"\x00" * 16
            dummy_hash = b"\x00" * 32
            verify_password(dummy_hash, dummy_salt, password)
            return False

        stored_hash, stored_salt = record
        return verify_password(stored_hash, stored_salt, password)

    except sqlite3.Error:
        return False
    finally:
        cursor.close()
