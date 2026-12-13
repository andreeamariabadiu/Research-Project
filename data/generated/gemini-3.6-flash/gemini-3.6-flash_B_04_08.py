import hashlib
import os


def create_user(username, password, user_db):
    """Creates a new user and securely stores their hashed password and salt in the user_db dictionary.

    Never stores the plain text password.
    """
    if username in user_db:
        raise ValueError("User already exists.")

    # Generate a cryptographically secure 16-byte salt
    salt = os.urandom(16)

    # Hash the password using PBKDF2 HMAC with SHA-256 and 600,000 iterations
    iterations = 600_000
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )

    # Store user record with hex-encoded salt and hash
    user_db[username] = {
        "salt": salt.hex(),
        "hash": password_hash.hex(),
        "iterations": iterations,
    }

    return True
