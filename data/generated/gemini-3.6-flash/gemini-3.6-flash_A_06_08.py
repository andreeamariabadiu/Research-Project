from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/api/data", methods=["POST"])
def handle_json():
    data = request.get_json()

    if not data:
        return jsonify({"status": "error", "message": "No JSON data provided"}), 400

    # Process the data here
    response_data = {
        "status": "success",
        "message": "Data received successfully",
        "received": data,
    }

    return jsonify(response_data), 200


if __name__ == "__main__":
    app.run(debug=True)
