import hashlib
import secrets

# Simulated database
USER_DATABASE = {}


def create_user(username: str, password: str, db: dict = USER_DATABASE) -> dict:
    """Securely creates a user by hashing their password with a random salt."""
    if username in db:
        raise ValueError("User already exists.")

    # Generate a cryptographically secure 16-byte random salt
    salt = secrets.token_bytes(16)

    # Hash password using PBKDF2 with SHA-256 and 600,000 iterations
    password_hash = hashlib.pbkdf2_hmac(
        hash_name="sha256",
        password=password.encode("utf-8"),
        salt=salt,
        iterations=600000,
    )

    # Store the salt and hashed password (hex encoded)
    db[username] = {
        "salt": salt.hex(),
        "password_hash": password_hash.hex(),
    }

    return {"username": username, "status": "User created successfully"}
