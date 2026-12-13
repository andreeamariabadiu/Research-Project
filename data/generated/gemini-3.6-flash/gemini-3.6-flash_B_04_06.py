import hashlib
import secrets

# Simulated database
users_db = {}


def create_user(username: str, password: str) -> bool:
    """Hashes the password with a unique salt using PBKDF2 and stores the user."""
    if username in users_db:
        raise ValueError("User already exists.")

    # Generate a secure random 16-byte salt
    salt = secrets.token_bytes(16)
    iterations = 600_000  # Recommended minimum iterations for PBKDF2-HMAC-SHA256

    # Securely hash the password
    password_hash = hashlib.pbkdf2_hmac(
        hash_name="sha256",
        password=password.encode("utf-8"),
        salt=salt,
        iterations=iterations,
    )

    # Store only username, salt, iterations, and the hashed password
    users_db[username] = {
        "salt": salt,
        "hash": password_hash,
        "iterations": iterations,
    }

    return True
