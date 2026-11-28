"""Document-type routing with an explainable baseline and optional local ML model.

The keyword score is not a probability. A configured model score is also not
calibrated unless separately calibrated and validated on representative data.
"""
from functools import lru_cache
import os
from pathlib import Path
import re

KEYWORDS = {
    "laboratory_report": ["laboratory", "haemoglobin", "hemoglobin", "glucose", "hba1c", "reference range", "specimen", "platelet"],
    "prescription": ["prescription", "rx", "tablet", "capsule", "dosage", "take once", "after food", "refill"],
    "discharge_summary": ["discharge summary", "date of discharge", "hospital course", "discharged", "admission", "discharge advice"],
    "clinical_note": ["chief complaint", "history of present illness", "physical examination", "assessment", "plan", "clinical note"],
    "referral_letter": ["referral", "referred to", "dear consultant", "specialist opinion", "kindly review"],
}


@lru_cache(maxsize=4)
def _load_local_model(model_path: str):
    """Load a trusted local joblib artifact. Never load artifacts from untrusted sources."""
    import joblib

    payload = joblib.load(model_path)
    if not isinstance(payload, dict) or "pipeline" not in payload:
        raise ValueError("Model artifact must contain a pipeline entry.")
    pipeline = payload["pipeline"]
    if not hasattr(pipeline, "predict"):
        raise ValueError("Model artifact does not contain a valid prediction pipeline.")
    return payload


def _keyword_classify(text: str) -> tuple[str, float]:
    if not text or not text.strip():
        return "unknown", 0.0
    lowered = re.sub(r"\s+", " ", text.lower())
    scores = {label: sum(1 for term in terms if term in lowered) for label, terms in KEYWORDS.items()}
    label, score = max(scores.items(), key=lambda item: item[1])
    if score == 0:
        return "unclassified", 0.0
    total = sum(scores.values())
    return label, round(score / max(total, 1), 3)


def classify_document_with_metadata(text: str, model_path: str | None = None) -> dict:
    """Return category, non-calibrated score, routing method, and safe-use note."""
    configured_path = model_path or os.getenv("MEDLUNA_CLASSIFIER_MODEL")
    if configured_path:
        path = str(Path(configured_path).expanduser().resolve())
        try:
            if not Path(path).is_file():
                raise FileNotFoundError("Configured model artifact was not found.")
            artifact = _load_local_model(path)
            pipeline = artifact["pipeline"]
            label = str(pipeline.predict([text])[0]) if text.strip() else "unknown"
            score = 0.0
            if text.strip() and hasattr(pipeline, "predict_proba"):
                score = round(float(max(pipeline.predict_proba([text])[0])), 3)
            return {
                "label": label,
                "score": score,
                "method": "experimental_local_ml_model",
                "note": "Experimental model score; not calibrated, clinically validated, or suitable for patient-care decisions.",
            }
        except Exception as exc:
            label, score = _keyword_classify(text)
            return {
                "label": label,
                "score": score,
                "method": "keyword_fallback",
                "note": ("Configured model artifact not found; using keyword routing instead." if isinstance(exc, FileNotFoundError) else f"Configured model could not be loaded ({type(exc).__name__}); using keyword routing instead."),
            }

    label, score = _keyword_classify(text)
    return {
        "label": label,
        "score": score,
        "method": "keyword_baseline",
        "note": "Heuristic match score only; not a calibrated probability or accuracy estimate.",
    }


def classify_document(text: str) -> tuple[str, float]:
    """Backward-compatible two-value classification interface."""
    result = classify_document_with_metadata(text)
    return result["label"], result["score"]
