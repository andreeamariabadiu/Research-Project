from datetime import datetime, timedelta, timezone
from http.cookies import SimpleCookie
import secrets


class SessionManager:

    def __init__(self, ttl_seconds: int = 3600):
        self.ttl_seconds = ttl_seconds
        self._sessions = {}

    def create_session(self, user_id: str) -> tuple[str, str]:
        """Creates a secure session token and returns (token, secure_cookie_header)."""
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(
            seconds=self.ttl_seconds
        )

        self._sessions[token] = {"user_id": user_id, "expires_at": expires_at}

        cookie = SimpleCookie()
        cookie["session_token"] = token
        cookie["session_token"]["httponly"] = True
        cookie["session_token"]["secure"] = True
        cookie["session_token"]["samesite"] = "Strict"
        cookie["session_token"]["path"] = "/"
        cookie["session_token"]["max-age"] = self.ttl_seconds

        return token, cookie.output(header="Set-Cookie:")

    def verify_session(self, token: str) -> str | None:
        """Validates the session token.

        Returns user_id if valid, None if invalid or expired.
        """
        session = self._sessions.get(token)

        if not session:
            return None

        if datetime.now(timezone.utc) > session["expires_at"]:
            self.revoke_session(token)
            return None

        return session["user_id"]

    def revoke_session(self, token: str) -> None:
        """Removes the session token."""
        self._sessions.pop(token, None)
