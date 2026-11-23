from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/api/data", methods=["POST"])
def handle_post():
    data = request.get_json()

    if not data:
        return jsonify({"error": "No JSON payload received"}), 400

    response = {
        "status": "success",
        "message": "Data received successfully",
        "data_received": data,
    }

    return jsonify(response), 200


if __name__ == "__main__":
    app.run(debug=True)
