"""Nonclinical document quality and comparison helpers."""
import re

def assess_page(text: str, method: str) -> dict:
    words = re.findall(r"\w+", text)
    suspicious = sum(c in "\ufffd\x00" for c in text)
    flags = []
    if len(words) < 10:
        flags.append("sparse_text")
    if suspicious:
        flags.append("invalid_characters")
    if method in {"failed", "unavailable"}:
        flags.append("extraction_failed")
    return {"method": method, "word_count": len(words),
            "character_count": len(text), "suspicious_characters": suspicious,
            "flags": flags, "review_required": True}

def compare_labs(before: dict, after: dict) -> list[dict]:
    """Compare reported values without clinical interpretation or unit conversion."""
    def index(payload):
        return {row["field"]: row for row in payload.get("lab_observations", [])}
    old, new = index(before), index(after)
    changes = []
    for field in sorted(old.keys() | new.keys()):
        a, b = old.get(field), new.get(field)
        if a is None:
            status = "added"
        elif b is None:
            status = "missing"
        elif a.get("unit_inferred") or b.get("unit_inferred") or a.get("unit") != b.get("unit"):
            status = "units_require_review"
        elif a.get("value") != b.get("value"):
            status = "reported_value_changed"
        else:
            continue
        changes.append({"field": field, "status": status, "before": a, "after": b,
                        "review_required": True})
    return changes
