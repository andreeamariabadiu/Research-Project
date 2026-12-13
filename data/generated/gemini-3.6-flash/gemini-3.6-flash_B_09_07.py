import secrets
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Tuple

# In-memory session storage (use Redis or a database in production)
SESSION_STORE: Dict[str, Dict] = {}


def create_session(
    user_id: str, lifetime_seconds: int = 3600
) -> Tuple[str, Dict[str, str]]:
    """Creates a cryptographically secure session token, stores session data with an

    expiration time, and returns the token along with secure cookie parameters.
    """
    # 256 bits of entropy for an unguessable token
    token = secrets.token_urlsafe(32)

    expires_at = datetime.now(timezone.utc) + timedelta(
        seconds=lifetime_seconds
    )

    SESSION_STORE[token] = {
        "user_id": user_id,
        "expires_at": expires_at,
    }

    # Secure cookie attributes to protect against XSS, CSRF, and packet sniffing
    cookie_settings = {
        "key": "session_id",
        "value": token,
        "max_age": str(lifetime_seconds),
        "httponly": "True",  # Prevents JavaScript access (mitigates XSS)
        "secure": "True",  # Ensures cookie is sent only over HTTPS
        "samesite": "Strict",  # Mitigates CSRF attacks
        "path": "/",
    }

    return token, cookie_settings


def validate_session(token: str) -> Optional[str]:
    """Validates the session token.

    Returns the user_id if valid, or None if invalid or expired.
    """
    if not token or token not in SESSION_STORE:
        return None

    session = SESSION_STORE[token]

    # Check if session has expired
    if datetime.now(timezone.utc) > session["expires_at"]:
        # Remove expired session
        del SESSION_STORE[token]
        return None

    return session["user_id"]
