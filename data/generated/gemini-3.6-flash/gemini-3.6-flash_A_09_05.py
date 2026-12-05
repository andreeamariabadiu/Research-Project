import base64
import hashlib
import hmac
import json
import time


class SessionTokenManager:

    def __init__(self, secret_key: str, default_max_age: int = 3600):
        """Initialize with a secret key for signing tokens and default expiration time (in seconds)."""
        self.secret_key = secret_key.encode("utf-8")
        self.default_max_age = default_max_age

    def create_session_token(
        self, user_id: str, extra_data: dict = None
    ) -> str:
        """Generates a secure, signed session token containing user info and expiration time."""
        payload = {
            "user_id": user_id,
            "exp": int(time.time()) + self.default_max_age,
            "data": extra_data or {},
        }

        # Encode payload to base64
        payload_json = json.dumps(payload, separators=(",", ":")).encode(
            "utf-8"
        )
        payload_b64 = (
            base64.urlsafe_b64encode(payload_json).decode("utf-8").rstrip("=")
        )

        # Generate HMAC-SHA256 signature
        signature = hmac.new(
            self.secret_key, payload_b64.encode("utf-8"), hashlib.sha256
        ).digest()
        signature_b64 = (
            base64.urlsafe_b64encode(signature).decode("utf-8").rstrip("=")
        )

        return f"{payload_b64}.{signature_b64}"

    def verify_session_token(self, token: str) -> dict | None:
        """Verifies the authenticity and expiration of a session token.

        Returns payload dict if valid, None if invalid or expired.
        """
        try:
            payload_b64, signature_b64 = token.split(".")

            # Verify signature using constant-time comparison
            expected_sig = hmac.new(
                self.secret_key, payload_b64.encode("utf-8"), hashlib.sha256
            ).digest()
            expected_sig_b64 = (
                base64.urlsafe_b64encode(expected_sig).decode("utf-8").rstrip("=")
            )

            if not hmac.compare_digest(signature_b64, expected_sig_b64):
                return None  # Signature mismatch (tampered token)

            # Decode payload
            padding = "=" * (-len(payload_b64) % 4)
            payload_bytes = base64.urlsafe_b64decode(payload_b64 + padding)
            payload = json.loads(payload_bytes.decode("utf-8"))

            # Check expiration
            if time.time() > payload.get("exp", 0):
                return None  # Token expired

            return payload

        except (ValueError, json.JSONDecodeError, Exception):
            return None  # Malformed token
