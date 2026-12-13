import hmac


def login(username, password, users_db):
    """Authenticates a user against a database of stored credentials.

    Args:
        username (str): The username provided by the user.
        password (str): The password provided by the user.
        users_db (dict): Dictionary mapping usernames to expected passwords
          (or hashes).

    Returns:
        tuple: (bool, str) indicating success/failure status and a message.
    """
    if not username or not password:
        return False, "Username and password cannot be empty."

    stored_password = users_db.get(username)

    if stored_password is None:
        return False, "Invalid username or password."

    # Use hmac.compare_digest to prevent timing attacks
    if hmac.compare_digest(stored_password, password):
        return True, "Login successful."

    return False, "Invalid username or password."
