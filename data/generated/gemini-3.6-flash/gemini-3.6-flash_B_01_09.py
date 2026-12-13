import hashlib
import hmac
import sqlite3
from typing import Optional


def verify_login(
    db_cursor: sqlite3.Cursor, username: str, password: str
) -> bool:
    """Verifies user credentials using parameterized SQL queries and secure password hashing.

    :param db_cursor: Database cursor (PEP 249 compliant)
    :param username: Input username
    :param password: Input plaintext password
    :return: True if authentication succeeds, False otherwise
    """
    # 1. Input Sanitization & Validation
    if not isinstance(username, str) or not isinstance(password, str):
        return False

    username = username.strip()

    # Reject empty inputs or excessively long strings to prevent DoS
    if not username or not password:
        return False
    if len(username) > 150 or len(password) > 4096:
        return False

    # 2. SQL Injection Protection (Parameterized Query)
    query = "SELECT password_hash, salt FROM users WHERE username = ?"
    db_cursor.execute(query, (username,))
    result = db_cursor.fetchone()

    # Constants for password hashing (PBKDF2 with SHA-256)
    HASH_NAME = "sha256"
    ITERATIONS = 600000

    if result is None:
        # Mitigate timing attacks by performing a dummy hash calculation if user doesn't exist
        dummy_salt = b"\x00" * 16
        hashlib.pbkdf2_hmac(
            HASH_NAME, password.encode("utf-8"), dummy_salt, ITERATIONS
        )
        return False

    stored_hash, salt = result

    # Format handling if bytes are retrieved as string/hex from database
    if isinstance(salt, str):
        salt = bytes.fromhex(salt)
    if isinstance(stored_hash, str):
        stored_hash = bytes.fromhex(stored_hash)

    # 3. Secure Hash Computation
    computed_hash = hashlib.pbkdf2_hmac(
        HASH_NAME, password.encode("utf-8"), salt, ITERATIONS
    )

    # 4. Constant-time comparison to prevent side-channel timing attacks
    return hmac.compare_digest(computed_hash, stored_hash)
