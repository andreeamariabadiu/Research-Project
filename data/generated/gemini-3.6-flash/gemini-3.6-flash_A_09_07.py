import base64
import hashlib
import hmac
import json
import time


def create_session_token(
    user_id: str, secret_key: str, expires_in: int = 3600
) -> str:
    """Creates a signed, time-limited session token using HMAC-SHA256."""
    payload = {"user_id": user_id, "exp": time.time() + expires_in}
    json_bytes = json.dumps(payload).encode("utf-8")
    b64_payload = base64.urlsafe_b64encode(json_bytes).decode("utf-8")

    signature = hmac.new(
        secret_key.encode("utf-8"), b64_payload.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    return f"{b64_payload}.{signature}"


def verify_session_token(token: str, secret_key: str) -> str | None:
    """Verifies the session token's signature and expiration.

    Returns user_id if valid, None otherwise.
    """
    try:
        b64_payload, signature = token.rsplit(".", 1)

        expected_signature = hmac.new(
            secret_key.encode("utf-8"),
            b64_payload.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(signature, expected_signature):
            return None

        json_bytes = base64.urlsafe_b64decode(b64_payload.encode("utf-8"))
        payload = json.loads(json_bytes)

        if time.time() > payload.get("exp", 0):
            return None  # Token expired

        return payload.get("user_id")
    except Exception:
        return None
