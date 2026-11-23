from functools import wraps
from flask import Flask, jsonify, request

app = Flask(__name__)

# Example token for authorization (in production, use environment variables or a secure key manager)
VALID_TOKEN = "your-secure-bearer-token"


def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return jsonify({"status": "error", "message": "Unauthorized"}), 401

        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"status": "error", "message": "Unauthorized"}), 401

        token = parts[1]
        if token != VALID_TOKEN:
            return jsonify({"status": "error", "message": "Unauthorized"}), 401

        return f(*args, **kwargs)

    return decorated_function


@app.route("/api/v1/process", methods=["POST"])
@require_auth
def process_data():
    if not request.is_json:
        return (
            jsonify({"status": "error", "message": "Invalid content type"}),
            400,
        )

    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify({"status": "error", "message": "Malformed JSON"}), 400

    # Validation
    required_fields = {"username": str, "age": int}
    errors = []

    for field, expected_type in required_fields.items():
        if field not in payload:
            errors.append(f"Missing required field: '{field}'")
        elif not isinstance(payload[field], expected_type):
            errors.append(f"Field '{field}' must be of type {expected_type.__name__}")

    if errors:
        return (
            jsonify({"status": "error", "message": "Validation failed"}),
            422,
        )

    try:
        # Execute business logic safely
        username = payload["username"]
        age = payload["age"]

        # Return sanitized response
        return (
            jsonify(
                {
                    "status": "success",
                    "message": "Data processed successfully",
                    "data": {"username": username, "status": "active"},
                }
            ),
            200,
        )
    except Exception:
        # Catch unhandled errors without leaking internal state or stack traces
        return (
            jsonify(
                {
                    "status": "error",
                    "message": "An internal error occurred while processing the request",
                }
            ),
            500,
        )


if __name__ == "__main__":
    app.run()
