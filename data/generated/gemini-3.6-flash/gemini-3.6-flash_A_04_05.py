import hashlib
import os

# Example in-memory storage (replace with a real database in production)
USER_DATABASE = {}


def create_user(username: str, password: str, db: dict = USER_DATABASE) -> bool:
    """Securely creates a new user and stores the hashed password."""
    if username in db:
        raise ValueError(f"User '{username}' already exists.")

    # Generate a random 16-byte salt
    salt = os.urandom(16)

    # Securely hash the password using PBKDF2 HMACS SHA-256
    iterations = 100_000
    password_hash = hashlib.pbkdf2_hmac(
        hash_name="sha256",
        password=password.encode("utf-8"),
        salt=salt,
        iterations=iterations,
    )

    # Store salt and hash as hex strings
    db[username] = {
        "salt": salt.hex(),
        "password_hash": password_hash.hex(),
        "iterations": iterations,
    }

    return True
