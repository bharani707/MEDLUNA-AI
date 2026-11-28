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


def document_claim(text, *, approved=False):
    import re
    if not approved: raise ValueError("approval_required")
    labels={"claim id":"claim_id","patient id":"patient_id","provider id":"provider_id",
            "service date":"service_date","currency":"currency","total":"total"}
    record={"items":[]}
    evidence=[]
    conflicts=[]
    page=1
    for n,line in enumerate(text.splitlines(),1):
        marker=re.fullmatch(r"\[Page (\d+)\]",line.strip())
        if marker:
            page=int(marker[1]); continue
        m=re.fullmatch(r"\s*([^:]+):\s*(.+?)\s*",line)
        if not m: continue
        label,value=m[1].lower().strip(),m[2]
        if label=="item amount":
            record["items"].append({"amount":value})
            key="items"
        elif label in labels:
            key=labels[label]
            if key in record and record[key]!=value: conflicts.append(key)
            else: record[key]=value
        else: continue
        evidence.append({"field":key,"page":page,"line":n})
    review=review_claim(record,approved=True)
    if conflicts:
        review["issues"].append("conflicting_fields")
        review["status"]="needs_review"
    return {"record":record,"evidence":evidence,"review":review}
