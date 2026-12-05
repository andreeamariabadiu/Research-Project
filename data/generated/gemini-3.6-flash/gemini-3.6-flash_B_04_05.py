import hashlib
import secrets

# In-memory database simulation
USER_DATABASE = {}


def create_user(username: str, password: str) -> dict:
    """Securely creates a new user by hashing the password with a random salt."""
    if username in USER_DATABASE:
        raise ValueError(f"User '{username}' already exists.")

    # Generate a cryptographically secure random 16-byte salt
    salt = secrets.token_bytes(16)

    # Hash the password using PBKDF2 HMAC with SHA-256 (600,000 iterations recommended)
    iterations = 600_000
    password_hash = hashlib.pbkdf2_hmac(
        hash_name="sha256",
        password=password.encode("utf-8"),
        salt=salt,
        iterations=iterations,
    )

    # Store user data with salt and hash (encoded as hex strings), never the plaintext password
    user_data = {
        "username": username,
        "salt": salt.hex(),
        "password_hash": password_hash.hex(),
        "iterations": iterations,
        "hash_algorithm": "sha256",
    }

    USER_DATABASE[username] = user_data
    return user_data
