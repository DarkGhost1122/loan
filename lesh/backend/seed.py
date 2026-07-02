"""
seed.py – Seeds the database with branch, user, client, loan, payment, and CBO attendance data.

Run once:
    cd backend
    python seed.py

Safe to run multiple times – skips existing records.
"""
import sys
import os
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv()

# Add backend dir to path so imports work
sys.path.insert(0, os.path.dirname(__file__))

from db import get_db
from auth import hash_password
from models.users import new_user
from models.branches import new_branch
from models.cbos import new_cbo
from models.clients import new_client
from models.loans import new_loan

def seed():
    db = get_db()

    # ── Users & Credit Officers ───────────────────────────────────────────
    admin_username = "asindu"
    if db.users.find_one({"username": admin_username}):
        print(f"  [SKIP] User '{admin_username}' already exists.")
    else:
        hashed = hash_password("1234")
        doc = new_user(
            username=admin_username,
            password_hash=hashed,
            display_name="ASINDU YASITH",
            role="admin",
        )
        db.users.insert_one(doc)
        print(f"  [OK]   Created admin user '{admin_username}' (password: 1234)")

    officers = [
        ("officer1", "LESHAN DANANJAYA"),
        ("officer2", "SAMAN KUMARA")
    ]
    for u, name in officers:
        if db.users.find_one({"username": u}):
            print(f"  [SKIP] User '{u}' already exists.")
        else:
            db.users.insert_one(new_user(u, hash_password("1234"), name, "credit_officer"))
            print(f"  [OK]   Created credit officer '{u}' ({name})")

    # ── Branches ───────────────────────────────────────────────────────────
    branches_to_seed = [
        ("ANAMADUWA", "AND"),
        ("COLOMBO",   "CMB"),
        ("KANDY",     "KDY"),
        ("GALLE",     "GAL"),
    ]
    for name, code in branches_to_seed:
        if db.branches.find_one({"code": code}):
            print(f"  [SKIP] Branch '{name}' already exists.")
        else:
            db.branches.insert_one(new_branch(name, code))
            print(f"  [OK]   Created branch '{name}' ({code})")

    # ── CBOs ───────────────────────────────────────────────────────────────
    cbos = [
        ("PAHALAGAMA 01", "ANAMADUWA", "officer1"),
        ("ANAMADUWA CBO 2", "ANAMADUWA", "officer2"),
        ("BURUTHAKALE-01-001", "ANAMADUWA", "officer1"),
        ("001 -- BURUTHAKALE-01", "ANAMADUWA", "officer1")
    ]
    for name, branch, officer in cbos:
        if db.cbos.find_one({"name": name}):
            print(f"  [SKIP] CBO '{name}' already exists.")
        else:
            db.cbos.insert_one(new_cbo(name, branch, officer))
            print(f"  [OK]   Created CBO '{name}'")

    # ── Clients ────────────────────────────────────────────────────────────
    clients = [
        {
            "nic": "596212000V",
            "first_name": "W.",
            "last_name": "NIRMALA",
            "branch": "ANAMADUWA",
            "cbo": "PAHALAGAMA 01",
            "contact": "0760210886",
            "gender": "Female",
            "client_level": "Level 0"
        },
        {
            "nic": "197865103120",
            "first_name": "W.C.",
            "last_name": "SANDAMALI FERNANDO",
            "branch": "ANAMADUWA",
            "cbo": "PAHALAGAMA 01",
            "contact": "0741997615",
            "title": "Mrs",
            "initials": "W.C.",
            "names_denoted_by_initials": "WATTAGE CHANDRIKA",
            "gender": "Female",
            "dob": "1978-05-30",
            "civil_status": "Married",
            "mobile_no": "0741997615",
            "land_phone": "-0720997615",
            "house_no": "395",
            "street_address": "395, GRAMALOKA MAWATHA, K C DE SILVA PURAYA, THIMBIRIGASKATUWA",
            "client_level": "Level 0",
            "bank_accounts": [
                {"bank": "People's Bank", "branch": "Anamaduwa", "account_number": "123-456-789-0", "is_default": True}
            ]
        },
        {
            "nic": "905112848V",
            "first_name": "W.H.R",
            "last_name": "DILUMANTHI FERNANDO",
            "branch": "ANAMADUWA",
            "cbo": "PAHALAGAMA 01",
            "contact": "0782717217",
            "gender": "Female",
            "client_level": "Level 0"
        },
        {
            "nic": "665661016V",
            "first_name": "W.J.S",
            "last_name": "DAMAYANTHI",
            "branch": "ANAMADUWA",
            "cbo": "PAHALAGAMA 01",
            "contact": "0775447034",
            "gender": "Female",
            "client_level": "Level 0"
        }
    ]
    for c in clients:
        if db.clients.find_one({"nic": c["nic"]}):
            print(f"  [SKIP] Client '{c['nic']}' already exists.")
        else:
            db.clients.insert_one(new_client(**c))
            print(f"  [OK]   Created client '{c['nic']}'")

    # ── Loans ──────────────────────────────────────────────────────────────
    loans = [
        {
            "loan_no": "1666800630974",
            "branch": "ANAMADUWA",
            "credit_officer": "officer1",
            "cbo": "PAHALAGAMA 01",
            "client_id": "596212000V",
            "amount": 50000.0,
            "loan_type": "Micro Finance",
            "status": "Disbursed"
        },
        {
            "loan_no": "1666800703746",
            "branch": "ANAMADUWA",
            "credit_officer": "officer1",
            "cbo": "PAHALAGAMA 01",
            "client_id": "197865103120",
            "amount": 80000.0,
            "loan_type": "Micro Finance",
            "status": "Disbursed"
        },
        {
            "loan_no": "1666800788576",
            "branch": "ANAMADUWA",
            "credit_officer": "officer1",
            "cbo": "PAHALAGAMA 01",
            "client_id": "905112848V",
            "amount": 60000.0,
            "loan_type": "Micro Finance",
            "status": "Approved"
        }
    ]
    for l in loans:
        if db.loans.find_one({"loan_no": l["loan_no"]}):
            print(f"  [SKIP] Loan '{l['loan_no']}' already exists.")
        else:
            cl = db.clients.find_one({"nic": l["client_id"]})
            if cl:
                l["client_id"] = str(cl["_id"])
            db.loans.insert_one(new_loan(**l))
            print(f"  [OK]   Created loan '{l['loan_no']}'")

    # ── Payments ───────────────────────────────────────────────────────────
    disbursed_loan_1 = db.loans.find_one({"loan_no": "1666800630974"})
    if disbursed_loan_1 and db.payments.count_documents({"loan_id": str(disbursed_loan_1["_id"])}) == 0:
        db.payments.insert_many([
            {"loan_id": str(disbursed_loan_1["_id"]), "amount": 25000.0, "payment_date": datetime.now(timezone.utc), "collected_by": "officer1"},
        ])
        print("  [OK]   Created payments for loan 1666800630974")

    disbursed_loan_2 = db.loans.find_one({"loan_no": "1666800703746"})
    if disbursed_loan_2 and db.payments.count_documents({"loan_id": str(disbursed_loan_2["_id"])}) == 0:
        db.payments.insert_many([
            {"loan_id": str(disbursed_loan_2["_id"]), "amount": 20000.0, "payment_date": datetime.now(timezone.utc), "collected_by": "officer1"},
            {"loan_id": str(disbursed_loan_2["_id"]), "amount": 20000.0, "payment_date": datetime.now(timezone.utc), "collected_by": "officer1"},
        ])
        print("  [OK]   Created payments for loan 1666800703746")

    # ── CBO Attendance Meetings ─────────────────────────────────────────────
    meetings = [
        {"cbo_name": "001 -- BURUTHAKALE-01", "meeting_date": datetime(2024, 10, 1, 0, 0, tzinfo=timezone.utc), "credit_officer": "LESHAN DANANJAYA", "branch": "ANAMADUWA", "status": "Unmarked"},
        {"cbo_name": "001 -- BURUTHAKALE-01", "meeting_date": datetime(2024, 10, 8, 0, 0, tzinfo=timezone.utc), "credit_officer": "LESHAN DANANJAYA", "branch": "ANAMADUWA", "status": "Unmarked"},
        {"cbo_name": "001 -- BURUTHAKALE-01", "meeting_date": datetime(2026, 2, 17, 0, 0, tzinfo=timezone.utc), "credit_officer": "LESHAN DANANJAYA", "branch": "ANAMADUWA", "status": "Unmarked"},
        {"cbo_name": "001 -- BURUTHAKALE-01", "meeting_date": datetime(2026, 2, 24, 0, 0, tzinfo=timezone.utc), "credit_officer": "LESHAN DANANJAYA", "branch": "ANAMADUWA", "status": "Unmarked"},
        {"cbo_name": "001 -- BURUTHAKALE-01", "meeting_date": datetime(2026, 3, 3, 0, 0, tzinfo=timezone.utc), "credit_officer": "LESHAN DANANJAYA", "branch": "ANAMADUWA", "status": "Unmarked"},
        {"cbo_name": "001 -- BURUTHAKALE-01", "meeting_date": datetime(2026, 3, 10, 0, 0, tzinfo=timezone.utc), "credit_officer": "LESHAN DANANJAYA", "branch": "ANAMADUWA", "status": "Unmarked"},
        {"cbo_name": "001 -- BURUTHAKALE-01", "meeting_date": datetime(2026, 3, 17, 0, 0, tzinfo=timezone.utc), "credit_officer": "LESHAN DANANJAYA", "branch": "ANAMADUWA", "status": "Unmarked"},
        {"cbo_name": "001 -- BURUTHAKALE-01", "meeting_date": datetime(2026, 3, 24, 0, 0, tzinfo=timezone.utc), "credit_officer": "LESHAN DANANJAYA", "branch": "ANAMADUWA", "status": "Unmarked"},
    ]
    for m in meetings:
        if db.cbo_attendance.find_one({"cbo_name": m["cbo_name"], "meeting_date": m["meeting_date"]}):
            pass
        else:
            db.cbo_attendance.insert_one(m)
            print(f"  [OK]   Created CBO meeting for {m['meeting_date'].strftime('%Y-%m-%d')}")

    print("\n  Seed complete. You can now log in with asindu / 1234")


if __name__ == "__main__":
    seed()
