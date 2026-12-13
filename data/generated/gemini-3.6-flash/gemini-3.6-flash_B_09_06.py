import base64
import hashlib
import hmac
import json
import secrets
import time
from http.cookies import SimpleCookie
from typing import Any, Dict, Optional, Tuple


class SecureSessionManager:

    def __init__(
        self, secret_key: Optional[bytes] = None, default_max_age: int = 3600
    ):
        """Initialize with a secret key (generated securely if not provided) and default TTL."""
        self.secret_key = secret_key or secrets.token_bytes(32)
        self.default_max_age = default_max_age

    def create_session(
        self,
        user_id: str,
        additional_data: Optional[Dict[str, Any]] = None,
        max_age: Optional[int] = None,
    ) -> Tuple[str, str]:
        """Creates a signed, expiring session token and returns (token, set_cookie_header)."""
        max_age = max_age if max_age is not None else self.default_max_age
        exp_time = int(time.time()) + max_age

        payload = {
            "user_id": user_id,
            "exp": exp_time,
            "nonce": secrets.token_hex(16),
            "data": additional_data or {},
        }

        # Encode payload to base64
        payload_json = json.dumps(payload, separators=(",", ":")).encode(
            "utf-8"
        )
        b64_payload = (
            base64.urlsafe_b64encode(payload_json).decode("utf-8").rstrip("=")
        )

        # Create HMAC-SHA256 signature to prevent tampering
        signature = hmac.new(
            self.secret_key, b64_payload.encode("utf-8"), hashlib.sha256
        ).hexdigest()

        token = f"{b64_payload}.{signature}"

        # Generate secure cookie string
        cookie = SimpleCookie()
        cookie["session"] = token
        cookie["session"]["httponly"] = True
        cookie["session"]["secure"] = True
        cookie["session"]["samesite"] = "Strict"
        cookie["session"]["path"] = "/"
        cookie["session"]["max-age"] = max_age

        return token, cookie.output(header="Set-Cookie:")

    def verify_session(self, token: str) -> Optional[Dict[str, Any]]:
        """Verifies session token integrity and expiration.

        Returns user payload if valid, None if invalid or expired.
        """
        try:
            if not token or "." not in token:
                return None

            b64_payload, signature = token.rsplit(".", 1)

            # Verify signature using constant-time comparison against timing attacks
            expected_sig = hmac.new(
                self.secret_key, b64_payload.encode("utf-8"), hashlib.sha256
            ).hexdigest()

            if not hmac.compare_digest(expected_sig, signature):
                return None

            # Decode payload
            padding = "=" * (-len(b64_payload) % 4)
            payload_json = base64.urlsafe_b64decode(b64_payload + padding)
            payload = json.loads(payload_json.decode("utf-8"))

            # Check expiration
            if time.time() > payload.get("exp", 0):
                return None

            return payload

        except Exception:
            return None
