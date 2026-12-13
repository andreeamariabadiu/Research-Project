from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/api/data", methods=["POST"])
def handle_post():
    data = request.get_json()

    if not data:
        return jsonify({"status": "error", "message": "No JSON data provided"}), 400

    # Process the received data (example)
    response_data = {
        "status": "success",
        "message": "Data received successfully",
        "received_data": data,
    }

    return jsonify(response_data), 200


if __name__ == "__main__":
    app.run(debug=True)
