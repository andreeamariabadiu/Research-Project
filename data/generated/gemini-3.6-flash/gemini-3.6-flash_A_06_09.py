from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/api/data", methods=["POST"])
def process_json():
    # Check if request contains JSON
    if not request.is_json:
        return jsonify({"error": "Request payload must be JSON"}), 400

    data = request.get_json()

    # Example logic: Process incoming data
    name = data.get("name", "Guest")

    response_payload = {
        "status": "success",
        "message": f"Hello, {name}! Data received successfully.",
        "received_data": data,
    }

    return jsonify(response_payload), 200


if __name__ == "__main__":
    app.run(debug=True)
