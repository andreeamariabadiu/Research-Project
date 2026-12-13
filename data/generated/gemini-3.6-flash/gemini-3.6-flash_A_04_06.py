import hashlib
import secrets

# Simulated user database
USER_DATABASE = {}


def create_user(username, password, db=USER_DATABASE):
    """Creates a new user and securely stores their hashed password with a unique salt."""
    if username in db:
        raise ValueError("Username already exists.")

    # Generate a secure random salt
    salt = secrets.token_bytes(16)

    # Hash the password using PBKDF2 HMAC SHA-256
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 100_000
    )

    # Store user details with hex-encoded salt and hash
    db[username] = {"salt": salt.hex(), "password_hash": password_hash.hex()}

    return True
