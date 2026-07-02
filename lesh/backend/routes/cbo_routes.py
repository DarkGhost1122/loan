"""
routes/cbo_routes.py – Branches, CBOs, Credit Officers (lookup data).

GET /api/branches
GET /api/cbos?branch=<name>
GET /api/credit-officers?branch=<name>
"""
from flask import Blueprint, request, jsonify
from db import get_db

cbo_bp = Blueprint("cbo", __name__)


@cbo_bp.route("/api/branches", methods=["GET"])
def get_branches():
    db = get_db()
    branches = list(db.branches.find({"is_active": True}, {"_id": 0, "name": 1, "code": 1}))
    return jsonify({"success": True, "branches": branches}), 200


@cbo_bp.route("/api/cbos", methods=["GET"])
def get_cbos():
    db = get_db()
    branch = request.args.get("branch", "").strip()
    query = {"is_active": True}
    if branch and branch != "--all--":
        query["branch_id"] = branch
    cbos = list(db.cbos.find(query, {"_id": 0, "name": 1, "branch_id": 1, "credit_officer": 1}))
    return jsonify({"success": True, "cbos": cbos}), 200


@cbo_bp.route("/api/credit-officers", methods=["GET"])
def get_credit_officers():
    """Return distinct credit officers, optionally filtered by branch."""
    db = get_db()
    branch = request.args.get("branch", "").strip()
    query = {"is_active": True}
    if branch and branch != "--all--":
        query["branch"] = branch
    officers = list(db.users.find(
        {**query, "role": "credit_officer"},
        {"_id": 0, "username": 1, "display_name": 1}
    ))
    return jsonify({"success": True, "officers": officers}), 200
