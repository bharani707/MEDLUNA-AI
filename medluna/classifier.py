"""Explainable keyword baseline for document-type routing.

This is deliberately not presented as a trained or clinically validated model.
The score is a heuristic match score, not a calibrated probability.
"""
import re

KEYWORDS = {
    "laboratory_report": ["laboratory", "haemoglobin", "hemoglobin", "glucose", "hba1c", "reference range", "specimen", "platelet"],
    "prescription": ["prescription", "rx", "tablet", "capsule", "dosage", "take once", "after food", "refill"],
    "discharge_summary": ["discharge summary", "date of discharge", "hospital course", "discharged", "admission", "discharge advice"],
    "clinical_note": ["chief complaint", "history of present illness", "physical examination", "assessment", "plan", "clinical note"],
    "referral_letter": ["referral", "referred to", "dear consultant", "specialist opinion", "kindly review"],
}

def classify_document(text: str) -> tuple[str, float]:
    if not text or not text.strip():
        return "unknown", 0.0
    lowered = re.sub(r"\s+", " ", text.lower())
    scores = {label: sum(1 for term in terms if term in lowered) for label, terms in KEYWORDS.items()}
    label, score = max(scores.items(), key=lambda item: item[1])
    if score == 0:
        return "unclassified", 0.0
    # A routing heuristic only; deliberately cap and label as a non-probabilistic score.
    total = sum(scores.values())
    return label, round(score / max(total, 1), 3)
