import secrets
import time
from typing import Dict, Optional


class SessionManager:

    def __init__(self, ttl_seconds: int = 3600):
        self.ttl_seconds = ttl_seconds
        self._sessions: Dict[str, dict] = {}

    def create_session(self, user_id: str) -> str:
        """Generates a secure session token for a given user."""
        token = secrets.token_urlsafe(32)
        self._sessions[token] = {
            "user_id": user_id,
            "created_at": time.time(),
            "expires_at": time.time() + self.ttl_seconds,
        }
        return token

    def check_session(self, token: str) -> Optional[str]:
        """Validates the session token. Returns user_id if valid, else None."""
        session = self._sessions.get(token)
        if not session:
            return None

        if time.time() > session["expires_at"]:
            self.revoke_session(token)
            return None

        return session["user_id"]

    def revoke_session(self, token: str) -> bool:
        """Invalidates/logs out a session token."""
        return self._sessions.pop(token, None) is not None


# Example usage:
if __name__ == "__main__":
    manager = SessionManager(ttl_seconds=3600)  # 1 hour expiration

    # 1. Login & Token Creation
    user_id = "user_12345"
    token = manager.create_session(user_id)
    print(f"Generated Token: {token}")

    # 2. Token Check (Valid)
    active_user = manager.check_session(token)
    print(f"Check Valid Token: User ID = {active_user}")

    # 3. Token Check (Invalid/Revoked)
    manager.revoke_session(token)
    invalid_user = manager.check_session(token)
    print(f"Check Revoked Token: {invalid_user}")
