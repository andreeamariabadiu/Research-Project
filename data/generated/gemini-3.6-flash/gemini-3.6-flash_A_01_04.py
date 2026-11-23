import hashlib


def login(username, password, user_database):
    """Authenticates a user against a database of usernames and hashed passwords.

    Parameters:
        username (str): The username provided by the user.
        password (str): The plaintext password provided by the user.
        user_database (dict): A dictionary mapping usernames to SHA-256 hashed
          passwords.

    Returns:
        bool: True if credentials are valid, False otherwise.
    """
    if username not in user_database:
        return False

    # Hash the provided password using SHA-256
    hashed_password = hashlib.sha256(password.encode("utf-8")).hexdigest()

    # Compare hashed password with stored hash
    return user_database[username] == hashed_password
