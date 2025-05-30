from flask import Flask, jsonify, request
import os
from keycloak import KeycloakOpenID

app = Flask(__name__)

keycloak_openid = KeycloakOpenID(
    server_url=f"{os.getenv('AUTH_SERVER_URL')}/realms/{os.getenv('REALM')}",
    client_id=os.getenv("CLIENT_ID"),
    realm_name=os.getenv("REALM"),
    client_secret_key="",
)

def token_required(f):
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Unauthorized"}), 401
        token = auth_header.split(" ")[1]
        try:
            keycloak_openid.introspect(token)
        except Exception:
            return jsonify({"error": "Invalid token"}), 403
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route("/")
@token_required
def index():
    return jsonify({"message": "Welcome to the protected Flask API!"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
