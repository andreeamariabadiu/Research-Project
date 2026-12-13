import os
from functools import wraps
from flask import Flask, jsonify, request

app = Flask(__name__)

# Secret token for authentication (ideally retrieved from environment variables)
API_TOKEN = os.getenv("API_KEY", "secure-secret-token")


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Unauthorized"}), 401

        token = auth_header.split(" ")[1]
        if token != API_TOKEN:
            return jsonify({"error": "Unauthorized"}), 401

        return f(*args, **kwargs)

    return decorated


@app.route("/api/v1/data", methods=["POST"])
@require_auth
def handle_post():
    # Generic bad request response to avoid exposing specific validation rules/internals
    invalid_request_res = (
        jsonify({"status": "error", "message": "Invalid request payload"}),
        400,
    )

    if not request.is_json:
        return invalid_request_res

    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return invalid_request_res

        # Validate required fields and data types
        name = data.get("name")
        age = data.get("age")

        if not name or not isinstance(name, str) or len(name.strip()) == 0:
            return invalid_request_res

        if age is None or not isinstance(age, int) or age < 0:
            return invalid_request_res

        # Business logic processing here...

        return (
            jsonify(
                {
                    "status": "success",
                    "message": "Data successfully processed",
                }
            ),
            200,
        )

    except Exception:
        # Generic error message to prevent leaking system details/stack traces
        return (
            jsonify(
                {
                    "status": "error",
                    "message": "An error occurred while processing your request",
                }
            ),
            500,
        )


if __name__ == "__main__":
    app.run()
