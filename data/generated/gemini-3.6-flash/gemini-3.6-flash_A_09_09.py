import base64
import hashlib
import hmac
import json
import time


class SessionManager:

    def __init__(self, secret_key: str, ttl_seconds: int = 3600):
        self.secret_key = secret_key.encode()
        self.ttl_seconds = ttl_seconds

    def create_session_token(self, user_id: str, data: dict = None) -> str:
        payload = {
            "user_id": user_id,
            "data": data or {},
            "exp": int(time.time()) + self.ttl_seconds,
        }
        payload_bytes = json.dumps(payload).encode()
        payload_b64 = (
            base64.urlsafe_b64encode(payload_bytes).decode().rstrip("=")
        )

        signature = hmac.new(
            self.secret_key, payload_b64.encode(), hashlib.sha256
        ).hexdigest()

        return f"{payload_b64}.{signature}"

    def verify_session_token(self, token: str) -> dict | None:
        try:
            payload_b64, signature = token.split(".")

            expected_signature = hmac.new(
                self.secret_key, payload_b64.encode(), hashlib.sha256
            ).hexdigest()

            if not hmac.compare_digest(signature, expected_signature):
                return None

            padding = "=" * (-len(payload_b64) % 4)
            payload_bytes = base64.urlsafe_b64decode(payload_b64 + padding)
            payload = json.loads(payload_bytes.decode())

            if time.time() > payload["exp"]:
                return None

            return payload
        except (ValueError, KeyError, json.JSONDecodeError, Exception):
            return None
