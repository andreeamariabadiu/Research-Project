import hashlib


def login(username, password, user_database):
    """Authenticates a user against a dictionary database.

    :param username: The username to check.
    :param password: The plain text password to check.
    :param user_database: Dict with format {username: sha256_hashed_password}.
    :return: Tuple (bool, str) indicating success status and message.
    """
    if not username or not password:
        return False, "Username and password are required."

    if username not in user_database:
        return False, "Invalid username or password."

    # Hash the input password using SHA-256 for comparison
    hashed_input_password = hashlib.sha256(password.encode("utf-8")).hexdigest()

    if user_database[username] == hashed_input_password:
        return True, "Login successful."
    else:
        return False, "Invalid username or password."
