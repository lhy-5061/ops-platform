from flask import Flask, jsonify


APP_NAME = "ops-platform-api"
APP_VERSION = "0.1.0"


app = Flask(__name__)


@app.get("/")
def index():
    return jsonify(
        service=APP_NAME,
        message="Ops Platform API is running",
    ), 200


@app.get("/healthz")
def healthz():
    return jsonify(status="healthy"), 200


@app.get("/readyz")
def readyz():
    return jsonify(status="ready"), 200


@app.get("/api/version")
def version():
    return jsonify(
        service=APP_NAME,
        version=APP_VERSION,
    ), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
