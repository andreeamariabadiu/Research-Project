import hashlib
import secrets

# Mock storage for users
user_db = {}


def create_user(username: str, password: str) -> dict:
    """Creates a new user and securely stores the password hash with a salt.

    Never stores the plain text password.
    """
    if username in user_db:
        raise ValueError(f"User '{username}' already exists.")

    # Generate a cryptographically secure 16-byte salt
    salt = secrets.token_bytes(16)

    # Derive a secure hash using PBKDF2 with SHA-256 and 600,000 iterations
    password_hash = hashlib.pbkdf2_hmac(
        hash_name="sha256",
        password=password.encode("utf-8"),
        salt=salt,
        iterations=600_000,
    )

    # Store user record with hex-encoded salt and hash
    user_record = {"username": username, "salt": salt.hex(), "hash": password_hash.hex()}

    user_db[username] = user_record
    return user_record
