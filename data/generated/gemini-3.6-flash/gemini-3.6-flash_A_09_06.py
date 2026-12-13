from datetime import datetime, timedelta, timezone
import secrets
from typing import Dict, Optional


class SessionManager:

    def __init__(self, default_ttl_seconds: int = 3600):
        self.default_ttl = default_ttl_seconds
        self._sessions: Dict[str, dict] = {}

    def create_session(
        self, user_id: str, ttl_seconds: Optional[int] = None
    ) -> str:
        """Generates a secure session token and stores it with an expiration time."""
        token = secrets.token_urlsafe(32)
        ttl = ttl_seconds if ttl_seconds is not None else self.default_ttl
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl)

        self._sessions[token] = {"user_id": user_id, "expires_at": expires_at}

        return token

    def validate_session(self, token: str) -> Optional[str]:
        """Checks if a session token is valid and not expired.

        Returns user_id if valid, None otherwise.
        """
        session = self._sessions.get(token)
        if not session:
            return None

        if datetime.now(timezone.utc) > session["expires_at"]:
            self.revoke_session(token)
            return None

        return session["user_id"]

    def revoke_session(self, token: str) -> bool:
        """Revokes a session token (e.g., on logout)."""
        return self._sessions.pop(token, None) is not None
