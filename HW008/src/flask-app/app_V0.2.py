from flask import Flask, jsonify, request, send_from_directory
import requests
from jose import jwt
import json
import os

app = Flask(__name__)

KEYCLOAK_PUBLIC_KEY_URL = f"{os.getenv('AUTH_SERVER_URL')}/realms/{os.getenv('REALM')}/protocol/openid-connect/certs"
CLIENT_ID = os.getenv("CLIENT_ID")

def get_public_key():
    jwks = requests.get(KEYCLOAK_PUBLIC_KEY_URL).json()
    return jwks['keys'][0]  # usamos la primera key pública (RS256)

def token_required(f):
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization', None)
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401
        token = auth_header.split(" ")[1]

        try:
            key = get_public_key()
            public_key = {
                "kty": key["kty"],
                "kid": key["kid"],
                "use": key["use"],
                "n": key["n"],
                "e": key["e"],
                "alg": key["alg"]
            }
            payload = jwt.decode(token, public_key, algorithms=['RS256'], audience='account', options={"verify_aud": False})
        except Exception as e:
            return jsonify({"error": "Invalid token", "details": str(e)}), 403

        return f(*args, **kwargs)

    wrapper.__name__ = f.__name__
    return wrapper

#@app.route("/")
#@token_required
#def index():
#    return jsonify({"message": "Welcome to the protected Flask API!"})


@app.route("/index.html")
def serve_index():
    return send_from_directory("static", "index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
