import os
import re
from functools import wraps
from flask import Flask, jsonify, request

app = Flask(__name__)

# Secret API key loaded from environment variable for security
API_KEY = os.getenv("API_KEY", "default-secure-key")
EMAIL_REGEX = r"^[\w\.-]+@[\w\.-]+\.\w+$"


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Unauthorized", "message": "Missing or invalid token"}), 401

        token = auth_header.split(" ")[1]
        if token != API_KEY:
            return jsonify({"error": "Unauthorized", "message": "Invalid credentials"}), 401

        return f(*args, **kwargs)

    return decorated


@app.route("/api/data", methods=["POST"])
@require_auth
def process_data():
    try:
        if not request.is_json:
            return (
                jsonify({"error": "Bad Request", "message": "Content-Type must be application/json"}),
                415,
            )

        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Bad Request", "message": "Invalid JSON payload"}), 400

        # Validate incoming fields
        username = data.get("username")
        email = data.get("email")

        errors = []
        if not username or not isinstance(username, str) or len(username.strip()) < 3:
            errors.append("Username must be a string with at least 3 characters")

        if not email or not isinstance(email, str) or not re.match(EMAIL_REGEX, email):
            errors.append("A valid email address is required")

        if errors:
            return jsonify({"error": "Validation Error", "details": errors}), 400

        # Business logic processing placeholder
        # ...

        return (
            jsonify(
                {
                    "status": "success",
                    "message": "Data processed successfully",
                }
            ),
            200,
        )

    except Exception:
        # Log detailed exception internally in real application
        # app.logger.error("Internal processing error: %s", exc)
        return (
            jsonify(
                {
                    "error": "Internal Server Error",
                    "message": "An unexpected error occurred. Please try again later.",
                }
            ),
            500,
        )


if __name__ == "__main__":
    app.run()
