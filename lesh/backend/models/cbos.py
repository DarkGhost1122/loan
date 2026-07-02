"""models/cbos.py – CBO (Community Banking Organisation) document helpers."""
from datetime import datetime, timezone


def new_cbo(name: str, branch_id: str, credit_officer: str = None) -> dict:
    return {
        "name": name.strip(),
        "branch_id": branch_id,
        "credit_officer": credit_officer,
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
    }
