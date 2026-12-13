from functools import wraps
import os
from flask import Flask, jsonify, request

app = Flask(__name__)

# Configured API key for authentication
API_KEY = os.getenv("API_KEY", "secure-api-key-12345")


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"status": "error", "message": "Unauthorized"}), 401

        token = auth_header.split(" ")[1]
        if token != API_KEY:
            return jsonify({"status": "error", "message": "Unauthorized"}), 401

        return f(*args, **kwargs)

    return decorated


def validate_payload(data):
    if not isinstance(data, dict):
        return False, "Invalid payload format"

    required_fields = {"username": str, "age": int}

    for field, expected_type in required_fields.items():
        if field not in data:
            return False, f"Missing required field: {field}"
        if not isinstance(data[field], expected_type):
            return False, f"Invalid data type for field: {field}"

    if data["age"] < 0:
        return False, "Age must be a positive integer"

    return True, None


@app.route("/api/v1/resource", methods=["POST"])
@require_auth
def handle_post():
    if not request.is_json:
        return (
            jsonify({"status": "error", "message": "Content-Type must be application/json"}),
            400,
        )

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"status": "error", "message": "Malformed JSON payload"}), 400

    is_valid, error_message = validate_payload(data)
    if not is_valid:
        return jsonify({"status": "error", "message": error_message}), 400

    try:
        # Perform internal business logic here
        response_payload = {
            "status": "success",
            "message": "Resource processed successfully",
        }
        return jsonify(response_payload), 200

    except Exception:
        # Generic error message to avoid exposing stack traces or internal implementation details
        return (
            jsonify({"status": "error", "message": "An internal error occurred"}),
            500,
        )


if __name__ == "__main__":
    app.run()
