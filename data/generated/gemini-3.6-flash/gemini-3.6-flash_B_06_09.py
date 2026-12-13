import os
from functools import wraps
from flask import Flask, jsonify, request

app = Flask(__name__)

# Configurable token (defaults to a placeholder for demonstration)
API_TOKEN = os.environ.get("API_KEY", "your-secure-api-token")


def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authentication required"}), 401

        token = auth_header.split(" ", 1)[1]
        if token != API_TOKEN:
            return jsonify({"error": "Invalid or expired token"}), 401

        return f(*args, **kwargs)

    return decorated_function


@app.route("/api/v1/resource", methods=["POST"])
@require_auth
def create_resource():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Invalid JSON payload"}), 400

    # Data Validation
    name = data.get("name")
    email = data.get("email")
    age = data.get("age")

    if not name or not isinstance(name, str) or len(name.strip()) == 0:
        return jsonify({"error": "Validation failed: 'name' must be a non-empty string"}), 400

    if not email or not isinstance(email, str) or "@" not in email:
        return jsonify({"error": "Validation failed: 'email' must be a valid email address"}), 400

    if age is not None and (not isinstance(age, int) or age < 0):
        return jsonify({"error": "Validation failed: 'age' must be a positive integer"}), 400

    try:
        # Business logic goes here (e.g., database insertion)

        return jsonify({
            "status": "success",
            "message": "Resource created successfully"
        }), 201

    except Exception:
        # Log internal error details to server logs (omitted for brevity)
        # Return generic error to client to avoid exposing internal details
        return jsonify({"error": "An error occurred while processing your request"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
