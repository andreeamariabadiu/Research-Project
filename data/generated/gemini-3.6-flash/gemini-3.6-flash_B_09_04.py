import base64
import hashlib
import hmac
from http.cookies import SimpleCookie
import json
import secrets
import time
from typing import Optional


class SecureSessionManager:

    def __init__(
        self,
        secret_key: Optional[bytes] = None,
        default_ttl: int = 3600,
        cookie_name: str = "session_token",
    ):
        self.secret_key = secret_key or secrets.token_bytes(32)
        self.default_ttl = default_ttl
        self.cookie_name = cookie_name

    def create_session(
        self, user_id: str, ttl: Optional[int] = None
    ) -> tuple[str, SimpleCookie]:
        """Generates a cryptographically signed token and sets secure cookie headers."""
        ttl = ttl if ttl is not None else self.default_ttl
        expires_at = int(time.time()) + ttl

        # Payload containing user identifier, expiration timestamp, and a random nonce
        payload = {
            "user_id": user_id,
            "exp": expires_at,
            "nonce": secrets.token_hex(16),
        }

        # Encode payload to base64
        payload_json = json.dumps(payload, separators=(",", ":")).encode(
            "utf-8"
        )
        payload_b64 = (
            base64.urlsafe_b64encode(payload_json).decode("utf-8").rstrip("=")
        )

        # Compute HMAC-SHA256 signature to prevent tampering
        signature = hmac.new(
            self.secret_key, payload_b64.encode("utf-8"), hashlib.sha256
        ).hexdigest()

        token = f"{payload_b64}.{signature}"

        # Configure secure cookie settings
        cookie = SimpleCookie()
        cookie[self.cookie_name] = token
        cookie[self.cookie_name]["httponly"] = True  # Prevents XSS access
        cookie[self.cookie_name]["secure"] = True  # Ensures HTTPS transmission
        cookie[self.cookie_name][
            "samesite"
        ] = "Strict"  # Mitigates CSRF attacks
        cookie[self.cookie_name]["max-age"] = ttl
        cookie[self.cookie_name]["path"] = "/"

        return token, cookie

    def verify_session(self, token: str) -> Optional[dict]:
        """Validates token authenticity, signature integrity, and expiration."""
        try:
            payload_b64, signature = token.split(".", 1)

            # Constant-time comparison to prevent timing attacks
            expected_sig = hmac.new(
                self.secret_key, payload_b64.encode("utf-8"), hashlib.sha256
            ).hexdigest()

            if not hmac.compare_digest(signature, expected_sig):
                return None

            # Decode payload with proper base64 padding
            padding = "=" * (-len(payload_b64) % 4)
            payload_bytes = base64.urlsafe_b64decode(payload_b64 + padding)
            payload = json.loads(payload_bytes.decode("utf-8"))

            # Check token expiration time
            if time.time() > payload.get("exp", 0):
                return None

            return payload
        except Exception:
            return None
