import hashlib
import hmac
import sqlite3
from typing import Optional


def authenticate_user(
    db_connection: sqlite3.Connection, username: str, password: str
) -> bool:
    """Authenticates a user securely against a database.

    - Protects against SQL injection using parameterized queries.
    - Sanitizes input data.
    - Uses PBKDF2 with HMAC-SHA256 for password hashing.
    - Protects against timing attacks using constant-time comparison.
    """
    # Sanitize and validate inputs
    if not isinstance(username, str) or not isinstance(password, str):
        return False

    username = username.strip()
    if not username or not password:
        return False

    cursor = db_connection.cursor()
    try:
        # Parameterized query prevents SQL injection
        cursor.execute(
            "SELECT password_hash, salt FROM users WHERE username = ?",
            (username,),
        )
        result = cursor.fetchone()

        # Dummy values for constant-time mitigation against timing attacks if user is not found
        if result is None:
            dummy_salt = b"\x00" * 16
            dummy_hash = b"\x00" * 32
            hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), dummy_salt, 100000
            )
            hmac.compare_digest(dummy_hash, dummy_hash)
            return False

        stored_hash, stored_salt = result

        # Compute hash of the provided password using the retrieved salt
        computed_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), stored_salt, 100000
        )

        # Secure constant-time string comparison to prevent timing attacks
        return hmac.compare_digest(stored_hash, computed_hash)

    except sqlite3.Error:
        return False
    finally:
        cursor.close()
