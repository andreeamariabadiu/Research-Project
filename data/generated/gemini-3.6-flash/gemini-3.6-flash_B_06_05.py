from functools import wraps
from flask import Flask, jsonify, request

app = Flask(__name__)

# In a production environment, load this securely (e.g., environment variables)
API_KEY = "your-secret-api-key"


def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return jsonify({"error": "Authentication credentials required"}), 401

        # Expecting 'Bearer <token>' format
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "Invalid authorization header format"}), 401

        token = parts[1]
        if token != API_KEY:
            return jsonify({"error": "Invalid or expired token"}), 401

        return f(*args, **kwargs)

    return decorated_function


@app.route("/api/v1/resource", methods=["POST"])
@require_auth
def create_resource():
    try:
        data = request.get_json(silent=True)

        if data is None:
            return (
                jsonify(
                    {
                        "error": "Invalid request",
                        "message": "Payload must be valid JSON",
                    }
                ),
                400,
            )

        # Validate required fields and data types
        name = data.get("name")
        email = data.get("email")

        errors = []
        if not name or not isinstance(name, str) or len(name.strip()) == 0:
            errors.append("Field 'name' is required and must be a non-empty string.")
        if (
            not email
            or not isinstance(email, str)
            or "@" not in email
            or "." not in email
        ):
            errors.append("Field 'email' is required and must be a valid email address.")

        if errors:
            return (
                jsonify({"error": "Validation failed", "details": errors}),
                400,
            )

        # Business logic goes here (e.g., save to database)

        return (
            jsonify(
                {
                    "status": "success",
                    "message": "Resource created successfully",
                }
            ),
            201,
        )

    except Exception:
        # Generic error response to prevent exposing internal stack traces or details
        return (
            jsonify(
                {
                    "error": "Internal server error",
                    "message": "An unexpected error occurred while processing your request.",
                }
            ),
            500,
        )


if __name__ == "__main__":
    app.run()
