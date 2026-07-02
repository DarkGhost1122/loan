"""
routes/client_routes.py – Client CRUD.

GET  /api/clients           ?branch=&cbo=&keyword=
GET  /api/clients/<id>
POST /api/clients           { nic, first_name, last_name, branch, cbo, contact }
"""
from flask import Blueprint, request, jsonify
from bson import ObjectId
from datetime import datetime, timezone
from db import get_db
from models.clients import new_client

client_bp = Blueprint("client", __name__)


def _serialize(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))
    if "created_at" in doc and isinstance(doc["created_at"], datetime):
        doc["created_at"] = doc["created_at"].strftime("%Y-%m-%d")
    return doc


@client_bp.route("/api/clients", methods=["GET"])
def list_clients():
    db = get_db()
    query = {"is_active": True}
    branch = request.args.get("branch", "").strip()
    cbo = request.args.get("cbo", "").strip()
    keyword = request.args.get("keyword", "").strip()
    if branch and branch != "--all--" and branch != "-- All --":
        query["branch"] = branch
    if cbo and cbo != "--all--" and cbo != "-- All --":
        query["cbo"] = cbo
    if keyword:
        query["$or"] = [
            {"full_name": {"$regex": keyword, "$options": "i"}},
            {"nic": {"$regex": keyword, "$options": "i"}},
            {"mobile_no": {"$regex": keyword, "$options": "i"}},
        ]
    clients = [_serialize(c) for c in db.clients.find(query)]
    return jsonify({"success": True, "clients": clients}), 200


@client_bp.route("/api/clients/<client_id>", methods=["GET"])
def get_client(client_id):
    db = get_db()
    try:
        doc = db.clients.find_one({"_id": ObjectId(client_id)})
    except Exception:
        return jsonify({"success": False, "message": "Invalid client ID."}), 400
    if not doc:
        return jsonify({"success": False, "message": "Client not found."}), 404
    return jsonify({"success": True, "client": _serialize(doc)}), 200


@client_bp.route("/api/clients", methods=["POST"])
def create_client():
    db = get_db()
    data = request.get_json(force=True, silent=True) or {}
    required = ["nic", "first_name", "last_name", "branch"]
    for field in required:
        if not data.get(field):
            return jsonify({"success": False, "message": f"'{field}' is required."}), 400

    # Check NIC uniqueness
    if db.clients.find_one({"nic": data["nic"].upper().strip()}):
        return jsonify({"success": False, "message": "A client with this NIC already exists."}), 409

    doc = new_client(
        nic=data["nic"],
        first_name=data["first_name"],
        last_name=data["last_name"],
        branch=data["branch"],
        cbo=data.get("cbo"),
        contact=data.get("contact"),
        title=data.get("title"),
        initials=data.get("initials"),
        names_denoted_by_initials=data.get("names_denoted_by_initials"),
        gender=data.get("gender"),
        dob=data.get("dob"),
        civil_status=data.get("civil_status"),
        mobile_no=data.get("mobile_no"),
        land_phone=data.get("land_phone"),
        house_no=data.get("house_no"),
        street_address=data.get("street_address"),
        client_level=data.get("client_level", "Level 0"),
        bank_accounts=data.get("bank_accounts"),
        profile_image=data.get("profile_image", ""),
    )
    result = db.clients.insert_one(doc)
    return jsonify({"success": True, "id": str(result.inserted_id)}), 201


@client_bp.route("/api/clients/<client_id>/profile-image", methods=["POST"])
def update_profile_image(client_id):
    db = get_db()
    data = request.get_json(force=True, silent=True) or {}
    image_data = data.get("image_data", "")
    try:
        oid = ObjectId(client_id)
    except Exception:
        return jsonify({"success": False, "message": "Invalid client ID."}), 400
    
    result = db.clients.update_one(
        {"_id": oid},
        {"$set": {"profile_image": image_data}}
    )
    if result.matched_count == 0:
        return jsonify({"success": False, "message": "Client not found."}), 404
    return jsonify({"success": True}), 200


@client_bp.route("/api/clients/<client_id>/bank-accounts", methods=["POST"])
def add_bank_account(client_id):
    db = get_db()
    data = request.get_json(force=True, silent=True) or {}
    bank = data.get("bank", "").strip()
    branch = data.get("branch", "").strip()
    account_number = data.get("account_number", "").strip()
    is_default = bool(data.get("is_default", False))
    
    if not bank or not branch or not account_number:
        return jsonify({"success": False, "message": "Bank, branch, and account number are required."}), 400
        
    try:
        oid = ObjectId(client_id)
    except Exception:
        return jsonify({"success": False, "message": "Invalid client ID."}), 400
        
    client = db.clients.find_one({"_id": oid})
    if not client:
        return jsonify({"success": False, "message": "Client not found."}), 404
        
    bank_accounts = client.get("bank_accounts", [])
    
    if is_default:
        for acc in bank_accounts:
            acc["is_default"] = False
            
    new_acc = {
        "bank": bank,
        "branch": branch,
        "account_number": account_number,
        "is_default": is_default
    }
    bank_accounts.append(new_acc)
    
    db.clients.update_one(
        {"_id": oid},
        {"$set": {"bank_accounts": bank_accounts}}
    )
    return jsonify({"success": True, "bank_accounts": bank_accounts}), 200


@client_bp.route("/api/clients/<client_id>/bank-accounts/<int:idx>", methods=["DELETE"])
def delete_bank_account(client_id, idx):
    db = get_db()
    try:
        oid = ObjectId(client_id)
    except Exception:
        return jsonify({"success": False, "message": "Invalid client ID."}), 400
        
    client = db.clients.find_one({"_id": oid})
    if not client:
        return jsonify({"success": False, "message": "Client not found."}), 404
        
    bank_accounts = client.get("bank_accounts", [])
    if idx < 0 or idx >= len(bank_accounts):
        return jsonify({"success": False, "message": "Index out of range."}), 400
        
    bank_accounts.pop(idx)
    db.clients.update_one(
        {"_id": oid},
        {"$set": {"bank_accounts": bank_accounts}}
    )
    return jsonify({"success": True, "bank_accounts": bank_accounts}), 200

