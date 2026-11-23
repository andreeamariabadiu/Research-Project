import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Optional


class SessionManager:
    def __init__(self, secret_key: Optional[str] = None):
        self.secret_key = (secret_key or secrets.token_hex(32)).encode("utf-8")

    def create_session_token(
        self, user_id: str | int, expires_in: int = 3600
    ) -> str:
        """Creates a signed session token containing user ID and expiration timestamp."""
        payload = {"user_id": user_id, "exp": int(time.time()) + expires_in}
        payload_bytes = json.dumps(payload).encode("utf-8")
        payload_b64 = (
            base64.urlsafe_b64encode(payload_bytes).decode("utf-8").rstrip("=")
        )

        signature = hmac.new(
            self.secret_key, payload_b64.encode("utf-8"), hashlib.sha256
        ).hexdigest()

        return f"{payload_b64}.{signature}"

    def verify_session_token(self, token: str) -> Optional[dict]:
        """Validates a session token and returns the payload if valid, or None if invalid/expired."""
        try:
            payload_b64, signature = token.split(".")

            # Verify signature using constant-time comparison
            expected_sig = hmac.new(
                self.secret_key, payload_b64.encode("utf-8"), hashlib.sha256
            ).hexdigest()

            if not hmac.compare_digest(signature, expected_sig):
                return None

            # Decode payload
            padding = "=" * (-len(payload_b64) % 4)
            payload_bytes = base64.urlsafe_b64decode(payload_b64 + padding)
            payload = json.loads(payload_bytes.decode("utf-8"))

            # Check expiration
            if time.time() > payload.get("exp", 0):
                return None

            return payload
        except Exception:
            return None


# Usage Example:
if __name__ == "__main__":
    session_mgr = SessionManager()

    # Create token on login
    token = session_mgr.create_session_token(user_id="user_12345", expires_in=1800)
    print(f"Generated Token: {token}")

    # Verify token later
    session_data = session_mgr.verify_session_token(token)
    if session_data:
        print(f"Valid Session for User: {session_data['user_id']}")
    else:
        print("Invalid or Expired Token")
