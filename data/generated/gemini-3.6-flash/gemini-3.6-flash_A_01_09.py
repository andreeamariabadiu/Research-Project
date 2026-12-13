import hashlib
import hmac


def login(username, password, user_database):
    """Authenticates a user against a database containing hashed passwords.

    :param username: str - Username provided by the user.
    :param password: str - Plaintext password provided by the user.
    :param user_database: dict - Database mapping usernames to SHA-256 hashed
    passwords.
    :return: bool - True if credentials are valid, False otherwise.
    """
    if not username or not password or username not in user_database:
        return False

    # Hash the input password using SHA-256
    hashed_input = hashlib.sha256(password.encode("utf-8")).hexdigest()
    stored_hash = user_database[username]

    # Use compare_digest to prevent timing attacks
    return hmac.compare_digest(hashed_input, stored_hash)
