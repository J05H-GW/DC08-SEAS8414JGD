from flask import Flask, jsonify, request, send_from_directory
import requests
from jose import jwt
import json
import os

app = Flask(__name__)

# Configuración de Keycloak
REALM = os.getenv("REALM", "CentralIAM")
AUTH_SERVER_URL = os.getenv("AUTH_SERVER_URL", "http://localhost:8080")
KEYCLOAK_PUBLIC_KEY_URL = f"{AUTH_SERVER_URL}/realms/{REALM}/protocol/openid-connect/certs"

# Obtener la clave pública según el kid del token
def get_key_for_kid(kid):
    jwks = requests.get(KEYCLOAK_PUBLIC_KEY_URL).json()
    for key in jwks["keys"]:
        if key["kid"] == kid:
            return {
                "kty": key["kty"],
                "kid": key["kid"],
                "use": key["use"],
                "n": key["n"],
                "e": key["e"],
                "alg": key["alg"]
            }
    raise Exception(f"No matching key found for kid: {kid}")

# Decorador para proteger rutas
def token_required(f):
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", None)
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        token = auth_header.split(" ")[1]
        try:
            header = jwt.get_unverified_header(token)
            kid = header.get("kid")
            if not kid:
                return jsonify({"error": "Token missing 'kid' field"}), 403

            public_key = get_key_for_kid(kid)
            payload = jwt.decode(
                token,
                public_key,
                algorithms=["RS256"],
                options={"verify_aud": False}
            )
            request.user = payload

        except Exception as e:
            return jsonify({"error": "Invalid token", "details": str(e)}), 403

        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

# Ruta protegida por token
@app.route("/")
@token_required
def index():
    username = request.user.get("preferred_username", "unknown")
    return jsonify({"message": f"Welcome to the protected Flask API, {username}!"})

# Ruta pública de prueba
@app.route("/index.html")
def serve_index():
    return send_from_directory("static", "index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

