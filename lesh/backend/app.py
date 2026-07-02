"""
app.py – MACS MF Flask application entry point.

Run:
    cd backend
    python app.py

The server starts on http://localhost:5000 by default.
Set FLASK_PORT in .env to change the port.
"""
import os
import jwt as pyjwt
from flask import Flask, request, jsonify, g
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

# ── Create app ────────────────────────────────────────────────────────────
app = Flask(__name__)

# Allow all origins from localhost during development.
# In production, restrict to your actual domain.
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://localhost:*",
            "http://127.0.0.1:*",
            "null",          # file:// opened pages send Origin: null
        ],
        "supports_credentials": True,
    }
})

# ── Register Blueprints ───────────────────────────────────────────────────
from routes.auth_routes import auth_bp
from routes.loan_routes import loan_bp
from routes.cashier_routes import cashier_bp
from routes.client_routes import client_bp
from routes.cbo_routes import cbo_bp
from routes.cbo_mgmt_routes import cbo_mgmt_bp

app.register_blueprint(auth_bp)
app.register_blueprint(loan_bp)
app.register_blueprint(cashier_bp)
app.register_blueprint(client_bp)
app.register_blueprint(cbo_bp)
app.register_blueprint(cbo_mgmt_bp)

# ── JWT middleware – protect every /api/* except /api/login ───────────────
from auth import verify_token

PUBLIC_ENDPOINTS = {"/api/login", "/api/logout"}


@app.before_request
def require_auth():
    """Verify JWT on every /api/* request except public endpoints."""
    path = request.path
    if not path.startswith("/api/"):
        return  # static files etc.
    if path in PUBLIC_ENDPOINTS:
        return  # no auth needed

    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return jsonify({"success": False, "message": "Missing or invalid Authorization header."}), 401

    token = auth_header[7:]
    try:
        payload = verify_token(token)
        g.current_user = payload
    except pyjwt.ExpiredSignatureError:
        return jsonify({"success": False, "message": "Session expired. Please log in again."}), 401
    except pyjwt.InvalidTokenError:
        return jsonify({"success": False, "message": "Invalid token."}), 401


# ── Health check ──────────────────────────────────────────────────────────
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "MACS MF API"}), 200


# ── 404 / 405 JSON handlers ───────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "message": "Endpoint not found."}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"success": False, "message": "Method not allowed."}), 405


@app.errorhandler(500)
def internal_error(e):
    return jsonify({"success": False, "message": "Internal server error."}), 500


# ── Entry point ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    print(f"  MACS MF API running on http://localhost:{port}")
    print(f"  Debug mode: {debug}")
    app.run(host="0.0.0.0", port=port, debug=debug)
