import hashlib
import hmac

# Sample user database with pre-hashed passwords and salts
# Note: In a real app, store this in a secure database.
# Password for 'alice': 'Password123'
# Password for 'bob': 'SecurePass!45'
USER_DATABASE = {
    "alice": {
        "salt": "e5d8f2a1b4c7",
        "password_hash": hashlib.pbkdf2_hmac(
            "sha256", b"Password123", b"e5d8f2a1b4c7", 100000
        ).hex(),
    },
    "bob": {
        "salt": "a9b8c7d6e5f4",
        "password_hash": hashlib.pbkdf2_hmac(
            "sha256", b"SecurePass!45", b"a9b8c7d6e5f4", 100000
        ).hex(),
    },
}


def login(username, password, db=USER_DATABASE):
    """Authenticates a user against a stored database of credentials.

    Returns True if authentication succeeds, False otherwise.
    """
    user = db.get(username)
    if not user:
        return False

    salt = user["salt"].encode("utf-8")
    expected_hash = user["password_hash"]

    # Hash the input password using the stored salt and iteration count
    computed_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 100000
    ).hex()

    # Constant-time comparison to prevent timing attacks
    return hmac.compare_digest(computed_hash, expected_hash)
