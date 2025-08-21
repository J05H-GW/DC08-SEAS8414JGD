from flask import Flask, request, jsonify
import os
import ipaddress
import ast
from ping3 import ping  # nueva librería segura para hacer ping

app = Flask(__name__)

# Secure password from environment variable
PASSWORD = os.environ.get("APP_PASSWORD", "")

@app.route('/')
def hello():
    name = request.args.get('name', 'World')
    if not name.isalnum():
        return jsonify({"error": "Invalid name"}), 400
    return f"Hello, {name}!"

@app.route('/ping')
def ping_route():
    ip = request.args.get('ip')
    try:
        # Validate IP address
        ipaddress.ip_address(ip)
        response = ping(ip, timeout=1)
        if response is None:
            return jsonify({"error": "Ping failed"}), 500
        return f"Ping successful! Response time: {response:.4f} seconds"
    except ValueError:
        return jsonify({"error": "Invalid IP address"}), 400
    except Exception as e:
        return jsonify({"error": "Ping error", "details": str(e)}), 500

@app.route('/calculate')
def calculate():
    expression = request.args.get('expr')
    try:
        # Secure evaluation of arithmetic expressions only
        result = ast.literal_eval(expression)
        return str(result)
    except Exception:
        return jsonify({"error": "Invalid expression"}), 400

if __name__ == '__main__':
    # Restrict binding to localhost for security
    app.run(host='127.0.0.1', port=5000)
