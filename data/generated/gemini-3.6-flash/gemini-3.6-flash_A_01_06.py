import hashlib


def login(username, password, user_database):
    """Authenticates a user against a database.

    :param username: str, the username entered by the user
    :param password: str, the plain-text password entered by the user
    :param user_database: dict, dictionary formatted as {username:
    sha256_hashed_password}
    :return: bool, True if login is successful, False otherwise
    """
    if not username or not password:
        return False

    # Hash the provided password to compare with the stored hash
    hashed_password = hashlib.sha256(password.encode("utf-8")).hexdigest()

    # Retrieve stored hash safely
    stored_password_hash = user_database.get(username)

    if stored_password_hash and stored_password_hash == hashed_password:
        return True

    return False
