"""Synthetic administrative document review, not claim adjudication."""
from datetime import date
from decimal import Decimal, InvalidOperation

def review_claim(record, *, approved=False):
    if not approved: raise ValueError("approval_required")
    required=("claim_id","patient_id","provider_id","service_date","currency","total","items")
    missing=[k for k in required if record.get(k) is None or record.get(k)=="" or record.get(k)==[]]
    issues=[]
    try:
        date.fromisoformat(record.get("service_date",""))
    except (ValueError,TypeError):
        issues.append("invalid_service_date")
    try:
        total=Decimal(str(record["total"]))
        items=[Decimal(str(x["amount"])) for x in record["items"]]
        if not total.is_finite() or any(not x.is_finite() for x in items):
            issues.append("invalid_amount")
        elif total<0 or any(x<0 for x in items):
            issues.append("negative_amount")
        elif sum(items,Decimal(0))!=total:
            issues.append("total_mismatch")
    except (InvalidOperation,KeyError,TypeError,ValueError):
        issues.append("invalid_amount")
    return {"status":"needs_review" if missing or issues else "basic_checks_passed",
            "missing_fields":missing,"issues":issues,"review_required":True,
            "notice":"Not eligibility, coverage, coding, payment or claim approval."}
