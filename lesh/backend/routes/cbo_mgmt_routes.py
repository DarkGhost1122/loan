"""
routes/cbo_mgmt_routes.py – CBO Attendance, Group Management, CBO Management.

GET  /api/cbo-attendance            ?branch=&cbo=&filter=
POST /api/cbo-attendance/<id>/mark
POST /api/cbo-groups/add-client     { nic, group_code }
POST /api/cbo-members/add-client    { nic, cbo, position }
GET  /api/cbo-members               ?branch=&cbo=&group_code=
"""
from flask import Blueprint, request, jsonify
from bson import ObjectId
from datetime import datetime, timezone
from db import get_db

cbo_mgmt_bp = Blueprint("cbo_mgmt", __name__)


def _serialize(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))
    for f in ["meeting_date", "created_at"]:
        if doc.get(f) and isinstance(doc[f], datetime):
            doc[f] = doc[f].strftime("%Y-%m-%d")
    return doc


# ── CBO Attendance ────────────────────────────────────────────────────────

@cbo_mgmt_bp.route("/api/cbo-attendance", methods=["GET"])
def get_cbo_attendance():
    db = get_db()
    query = {}
    branch = request.args.get("branch", "").strip()
    cbo = request.args.get("cbo", "").strip()
    status_filter = request.args.get("filter", "").strip()

    if branch and branch != "--all--" and branch != "-- All --" and branch != "-- Select --":
        query["branch"] = branch
    if cbo and cbo != "--all--" and cbo != "-- All --" and cbo != "Select the CBO":
        query["cbo_name"] = cbo
    if status_filter:
        if status_filter == "Attendance Unmarked":
            query["status"] = "Unmarked"
        elif status_filter == "Attendance Marked":
            query["status"] = "Marked"

    attendance_list = [_serialize(a) for a in db.cbo_attendance.find(query)]
    return jsonify({"success": True, "attendance": attendance_list}), 200


@cbo_mgmt_bp.route("/api/cbo-attendance/<meeting_id>/mark", methods=["POST"])
def mark_cbo_attendance(meeting_id):
    db = get_db()
    try:
        oid = ObjectId(meeting_id)
    except Exception:
        return jsonify({"success": False, "message": "Invalid meeting ID."}), 400

    result = db.cbo_attendance.update_one(
        {"_id": oid},
        {"$set": {"status": "Marked"}}
    )
    if result.matched_count == 0:
        return jsonify({"success": False, "message": "Meeting not found."}), 404
    return jsonify({"success": True}), 200


# ── CBO Group Management ──────────────────────────────────────────────────

@cbo_mgmt_bp.route("/api/cbo-groups/add-client", methods=["POST"])
def add_client_to_group():
    db = get_db()
    data = request.get_json(force=True, silent=True) or {}
    nic = data.get("nic", "").strip().upper()
    group_code = data.get("group_code", "").strip()

    if not nic or not group_code:
        return jsonify({"success": False, "message": "NIC and Group Code are required."}), 400

    client = db.clients.find_one({"nic": nic})
    if not client:
        return jsonify({"success": False, "message": f"Client with NIC '{nic}' not found."}), 404

    # Update client group
    db.clients.update_one(
        {"_id": client["_id"]},
        {"$set": {
            "group_code": group_code,
            "has_group": True,
            "cbo_eligibility": "Eligible"
        }}
    )
    return jsonify({"success": True}), 200


# ── CBO Member Management ─────────────────────────────────────────────────

@cbo_mgmt_bp.route("/api/cbo-members/add-client", methods=["POST"])
def add_client_to_cbo():
    db = get_db()
    data = request.get_json(force=True, silent=True) or {}
    nic = data.get("nic", "").strip().upper()
    cbo = data.get("cbo", "").strip()
    position = data.get("position", "Member").strip()

    if not nic or not cbo:
        return jsonify({"success": False, "message": "NIC and CBO name are required."}), 400

    client = db.clients.find_one({"nic": nic})
    if not client:
        return jsonify({"success": False, "message": f"Client with NIC '{nic}' not found."}), 404

    # Update client CBO membership
    db.clients.update_one(
        {"_id": client["_id"]},
        {"$set": {
            "cbo": cbo,
            "cbo_position": position
        }}
    )
    return jsonify({"success": True}), 200


@cbo_mgmt_bp.route("/api/cbo-members", methods=["GET"])
def get_cbo_members():
    db = get_db()
    query = {"is_active": True}
    branch = request.args.get("branch", "").strip()
    cbo = request.args.get("cbo", "").strip()
    group_code = request.args.get("group_code", "").strip()

    if branch and branch != "--all--" and branch != "-- All --" and branch != "-- Select Branch --":
        query["branch"] = branch
    if cbo and cbo != "--all--" and cbo != "-- All --" and cbo != "-- Select CBO --":
        query["cbo"] = cbo
    if group_code:
        query["group_code"] = group_code

    members = []
    for doc in db.clients.find(query):
        # Format the client structure for the table
        m = {
            "id": str(doc["_id"]),
            "full_name": doc.get("full_name") or f"{doc.get('first_name','')} {doc.get('last_name','')}",
            "nic": doc.get("nic", ""),
            "cbo_position": doc.get("cbo_position", "Member"),
            "has_group": "Yes" if doc.get("has_group") else "No",
            "cbo_eligibility": doc.get("cbo_eligibility", "Eligible"),
            "group_code": doc.get("group_code", "")
        }
        members.append(m)

    return jsonify({"success": True, "members": members}), 200
