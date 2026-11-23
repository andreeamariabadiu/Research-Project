import hashlib
import hmac
import re
import sqlite3
from typing import Optional


def sanitize_input(input_str: str, max_length: int = 255) -> str:
    """Sanitizes string input by stripping whitespace, truncating to max length,

    and removing null bytes or control characters.
    """
    if not isinstance(input_str, str):
        return ""

    # Remove null bytes and non-printable control characters
    cleaned = re.sub(r"[\x00-\x1F\x7F]", "", input_str.strip())
    return cleaned[:max_length]


def verify_password(
    password: str, stored_hash: str, stored_salt: bytes
) -> bool:
    """Verifies a password against a stored PBKDF2 HMAC SHA-256 hash in constant time."""
    # Hash the provided password using the stored salt
    computed_hash = hashlib.pbkdf2_hmac(
        hash_name="sha256",
        password=password.encode("utf-8"),
        salt=stored_salt,
        iterations=600_000,
    ).hex()

    # Use hmac.compare_digest to prevent timing attacks
    return hmac.compare_digest(computed_hash, stored_hash)


def login_user(
    db_connection: sqlite3.Connection, raw_username: str, raw_password: str
) -> bool:
    """Authenticates a user securely.

    - Protects against SQL injection using parameterized queries.
    - Sanitizes input values.
    - Verifies passwords using PBKDF2 with constant-time string comparison.
    """
    # 1. Input Sanitization & Basic Validation
    username = sanitize_input(raw_username, max_length=50)
    password = raw_password  # Do not modify password characters, just check type and length

    if not username or not password or len(password) > 1024:
        return False

    # 2. Parameterized Query (SQL Injection Protection)
    query = "SELECT password_hash, salt FROM users WHERE username = ?"
    cursor = db_connection.cursor()

    try:
        cursor.execute(query, (username,))
        result: Optional[tuple] = cursor.fetchone()
    except sqlite3.Error:
        return False

    # User not found
    if result is None:
        # Perform dummy hash verification to prevent timing side-channel (user enumeration)
        dummy_salt = b"\x00" * 32
        dummy_hash = "0" * 64
        verify_password(password, dummy_hash, dummy_salt)
        return False

    stored_hash, stored_salt = result

    # 3. Secure Password Verification
    if isinstance(stored_salt, str):
        stored_salt = bytes.fromhex(stored_salt)

    return verify_password(password, stored_hash, stored_salt)
