import base64
import hashlib
import hmac
import json
import secrets
import time
from http.cookies import SimpleCookie
from typing import Optional


class SessionManager:

    def __init__(self, secret_key: str):
        self.secret_key = secret_key.encode("utf-8")

    def _sign(self, data: bytes) -> bytes:
        return hmac.new(self.secret_key, data, hashlib.sha256).digest()

    def create_session_token(self, user_id: str) -> str:
        """Generates a cryptographically secure, signed token with a unique nonce and timestamp."""
        payload = {
            "user_id": user_id,
            "created_at": int(time.time()),
            "nonce": secrets.token_hex(16),  # 128-bit entropy to ensure uniqueness
        }
        payload_bytes = json.dumps(payload, separators=(",", ":")).encode(
            "utf-8"
        )
        payload_b64 = (
            base64.urlsafe_b64encode(payload_bytes).rstrip(b"=").decode("utf-8")
        )

        signature = self._sign(payload_b64.encode("utf-8"))
        sig_b64 = (
            base64.urlsafe_b64encode(signature).rstrip(b"=").decode("utf-8")
        )

        return f"{payload_b64}.{sig_b64}"

    def verify_session_token(
        self, token: str, max_age_seconds: int = 3600
    ) -> Optional[str]:
        """Verifies signature, checks expiration, and returns the user_id if valid."""
        try:
            payload_b64, sig_b64 = token.split(".")

            # Constant-time signature verification to prevent timing attacks
            expected_sig = self._sign(payload_b64.encode("utf-8"))
            actual_sig = base64.urlsafe_b64decode(
                sig_b64 + "=="
            )  # Add padding if needed

            if not hmac.compare_digest(expected_sig, actual_sig):
                return None

            # Decode payload
            payload_bytes = base64.urlsafe_b64decode(payload_b64 + "==")
            payload = json.loads(payload_bytes.decode("utf-8"))

            # Expiration check
            created_at = payload.get("created_at", 0)
            if time.time() - created_at > max_age_seconds:
                return None

            return payload.get("user_id")
        except Exception:
            return None

    def create_cookie_header(
        self,
        token: str,
        cookie_name: str = "session_token",
        max_age_seconds: int = 3600,
    ) -> str:
        """Formats a secure HTTP header string for setting the session cookie."""
        cookie = SimpleCookie()
        cookie[cookie_name] = token
        cookie[cookie_name]["httponly"] = (
            True  # Prevents client-side access (XSS defense)
        )
        cookie[cookie_name]["secure"] = True  # Transmitted over HTTPS only
        cookie[cookie_name]["samesite"] = (
            "Lax"  # Mitigates CSRF (use 'Strict' if appropriate)
        )
        cookie[cookie_name]["max-age"] = max_age_seconds
        cookie[cookie_name]["path"] = "/"
        return cookie.output(header="Set-Cookie:")
