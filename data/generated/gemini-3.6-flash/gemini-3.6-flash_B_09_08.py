from datetime import datetime, timedelta, timezone
from http.cookies import SimpleCookie
import secrets

# In-memory store for session tokens (use Redis/database in production)
SESSION_STORE = {}


def create_session(user_id: str, max_age_seconds: int = 3600, secure: bool = True):
    """Creates a cryptographically secure session token and its Set-Cookie header.

    Returns:
        tuple: (token, set_cookie_header)
    """
    # 256 bits of entropy make the token unguessable
    token = secrets.token_urlsafe(32)

    expires_at = datetime.now(timezone.utc) + timedelta(seconds=max_age_seconds)

    # Store session metadata on the server
    SESSION_STORE[token] = {"user_id": user_id, "expires_at": expires_at}

    # Create secure cookie header
    cookie = SimpleCookie()
    cookie["session_token"] = token
    cookie["session_token"]["httponly"] = True  # Prevents JS/XSS access
    cookie["session_token"]["secure"] = secure  # Restricts to HTTPS only
    cookie["session_token"]["samesite"] = "Lax"  # Helps prevent CSRF attacks
    cookie["session_token"]["max-age"] = max_age_seconds
    cookie["session_token"]["path"] = "/"

    return token, cookie.output(header="Set-Cookie:")


def validate_session(token: str):
    """Validates the session token, checking existence and expiration.

    Returns:
        str | None: user_id if token is valid, None otherwise.
    """
    if not token or token not in SESSION_STORE:
        return None

    session_data = SESSION_STORE[token]

    # Check for token expiration
    if datetime.now(timezone.utc) > session_data["expires_at"]:
        revoke_session(token)
        return None

    return session_data["user_id"]


def revoke_session(token: str):
    """Deletes the session token (used for logout or cleanup)."""
    SESSION_STORE.pop(token, None)
