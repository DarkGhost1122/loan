"""
routes/cashier_routes.py – Loan Disbursement, Group Payments, Collection.

GET  /api/disburse-loans                   ?branch=&credit_officer=&cbo=
POST /api/disburse-loans/<id>/disburse
POST /api/disburse-loans/<id>/send-back
GET  /api/group-payments                   ?branch=&date=&cbo=&loan_type=
GET  /api/collection                       ?branch=&date=&loan_type=
"""
from flask import Blueprint, request, jsonify, g
from bson import ObjectId
from datetime import datetime, timezone
from db import get_db

cashier_bp = Blueprint("cashier", __name__)


def _serialize_loan(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))
    for f in ["reg_date", "disbursement_date", "created_at"]:
        if doc.get(f) and isinstance(doc[f], datetime):
            doc[f] = doc[f].strftime("%Y-%m-%d")
    return doc


# ── Loan Disbursement ─────────────────────────────────────────────────────

@cashier_bp.route("/api/disburse-loans", methods=["GET"])
def disburse_list():
    db = get_db()
    query = {"status": "Approved"}
    branch = request.args.get("branch", "").strip()
    officer = request.args.get("credit_officer", "").strip()
    cbo = request.args.get("cbo", "").strip()
    if branch and branch.lower() not in ("--all--", "all", ""):
        query["branch"] = branch
    if officer and officer.lower() not in ("--all--", "all", ""):
        query["credit_officer"] = officer
    if cbo and cbo.lower() not in ("--all--", "all", ""):
        query["cbo"] = cbo
    loans = [_serialize_loan(l) for l in db.loans.find(query)]
    return jsonify({"success": True, "loans": loans}), 200


@cashier_bp.route("/api/disburse-loans/<loan_id>/disburse", methods=["POST"])
def disburse_loan(loan_id):
    db = get_db()
    try:
        oid = ObjectId(loan_id)
    except Exception:
        return jsonify({"success": False, "message": "Invalid loan ID."}), 400

    result = db.loans.update_one(
        {"_id": oid, "status": "Approved"},
        {"$set": {"status": "Disbursed", "disbursement_date": datetime.now(timezone.utc)}}
    )
    if result.matched_count == 0:
        return jsonify({"success": False, "message": "Loan not found or not in Approved status."}), 404
    return jsonify({"success": True}), 200


@cashier_bp.route("/api/disburse-loans/<loan_id>/send-back", methods=["POST"])
def send_back_loan(loan_id):
    db = get_db()
    try:
        oid = ObjectId(loan_id)
    except Exception:
        return jsonify({"success": False, "message": "Invalid loan ID."}), 400

    result = db.loans.update_one(
        {"_id": oid, "status": "Approved"},
        {"$set": {"status": "Sent Back"}}
    )
    if result.matched_count == 0:
        return jsonify({"success": False, "message": "Loan not found or not in Approved status."}), 404
    return jsonify({"success": True}), 200


# ── Group Payments ────────────────────────────────────────────────────────

@cashier_bp.route("/api/group-payments", methods=["GET"])
def group_payments():
    db = get_db()
    query = {}
    branch = request.args.get("branch", "").strip()
    cbo = request.args.get("cbo", "").strip()
    loan_type = request.args.get("loan_type", "").strip()
    date_str = request.args.get("date", "").strip()

    if branch and branch.lower() not in ("--all--", "all", ""):
        query["branch"] = branch
    if cbo and cbo.lower() not in ("--all--", "all", ""):
        query["cbo"] = cbo
    if loan_type and loan_type.lower() not in ("--all--", "all", ""):
        query["loan_type"] = loan_type

    # Filter payments by date
    payments = []
    if date_str:
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            pq = {"payment_date": {"$gte": dt, "$lt": datetime(dt.year, dt.month, dt.day + 1)}}
            payments = list(db.payments.find(pq))
        except Exception:
            pass

    return jsonify({"success": True, "payments": payments}), 200


# ── Collection ─────────────────────────────────────────────────────────────

@cashier_bp.route("/api/collection", methods=["GET"])
def collection():
    db = get_db()
    query = {}
    branch = request.args.get("branch", "").strip()
    loan_type = request.args.get("loan_type", "").strip()
    if branch and branch.lower() not in ("--all--", "all", ""):
        query["branch"] = branch
    if loan_type and loan_type.lower() not in ("--all--", "all", ""):
        query["loan_type"] = loan_type

    loans = [_serialize_loan(l) for l in db.loans.find({**query, "status": "Active"})]
    return jsonify({"success": True, "loans": loans}), 200
