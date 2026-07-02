"""models/loans.py – Loan document helpers."""
from datetime import datetime, timezone


def new_loan(
    loan_no: str,
    branch: str,
    credit_officer: str,
    cbo: str,
    client_id: str,
    amount: float,
    loan_type: str = "Micro Finance",
    status: str = "Pending",
) -> dict:
    return {
        "loan_no": loan_no,
        "branch": branch,
        "credit_officer": credit_officer,
        "cbo": cbo,
        "client_id": client_id,
        "amount": amount,
        "loan_type": loan_type,    # "Micro Finance" | "Business" | "Customer" | "Micro Express"
        "status": status,          # "Pending" | "Approved" | "Disbursed" | "Active" | "Settled" | "Sent Back"
        "product": None,
        "disbursement_date": None,
        "reg_date": datetime.now(timezone.utc),
        "created_at": datetime.now(timezone.utc),
    }
