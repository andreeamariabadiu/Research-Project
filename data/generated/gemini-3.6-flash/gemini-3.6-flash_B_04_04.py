import hashlib
import os

# Simulated in-memory database for demonstration
USER_DATABASE = {}


def create_user(username: str, password: str) -> bool:
    """Creates a new user and stores their password securely using PBKDF2 with SHA-256."""
    if username in USER_DATABASE:
        raise ValueError(f"User '{username}' already exists.")

    # Generate a cryptographically secure random 16-byte salt
    salt = os.urandom(16)

    # Hash the password using PBKDF2 HMAC SHA-256 with 600,000 iterations
    iterations = 600_000
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )

    # Store salt, hash, and metadata (never the plaintext password)
    USER_DATABASE[username] = {
        "salt": salt,
        "hash": password_hash,
        "iterations": iterations,
        "algorithm": "sha256",
    }

    return True


def verify_password(username: str, password: str) -> bool:
    """Verifies a user's password against the stored secure hash."""
    user = USER_DATABASE.get(username)
    if not user:
        return False

    # Compute hash using the provided password and stored salt
    computed_hash = hashlib.pbkdf2_hmac(
        user["algorithm"], password.encode("utf-8"), user["salt"], user["iterations"]
    )

    # Use constant-time comparison to prevent timing attacks
    return hashlib.compare_digest(computed_hash, user["hash"])
