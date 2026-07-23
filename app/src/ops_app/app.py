from flask import Flask, jsonify

from ops_app.config import Config


app = Flask(__name__)
app.config.from_object(Config)


@app.get("/")
def index():
    return jsonify(
        service=app.config["APP_NAME"],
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
        service=app.config["APP_NAME"],
        version=app.config["APP_VERSION"],
    ), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
