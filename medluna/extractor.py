"""Transparent starter-pattern extraction. Values require human verification."""
import re

def _first(pattern: str, text: str, flags=re.IGNORECASE):
    match = re.search(pattern, text, flags)
    return match.group(1).strip() if match else None

def extract_fields(text: str) -> dict:
    age = _first(r"\b(?:age|aged)\s*[:\-]?\s*(\d{1,3})\s*(?:years?|yrs?)?\b", text)
    patient_id = _first(r"\b(?:patient\s*id|uhid|mrn|record\s*no)\s*[:#\-]?\s*([A-Z0-9\-/]+)", text)
    date = _first(r"\b(?:date|report\s*date|visit\s*date)\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})", text)
    def value(pattern):
        found = _first(pattern, text)
        return found
    return {
        "patient_id": patient_id,
        "age_years": age,
        "document_date": date,
        "hemoglobin": value(r"\b(?:haemoglobin|hemoglobin|hb)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:g/dl)?"),
        "glucose": value(r"\b(?:blood\s+)?glucose\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:mg/dl)?"),
        "hba1c": value(r"\bhba1c\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*%?"),
        "total_cholesterol": value(r"\btotal\s+cholesterol\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:mg/dl)?"),
        "blood_pressure": value(r"\b(?:bp|blood\s+pressure)\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})"),
        "medication_mentions": _medication_mentions(text),
    }

def _medication_mentions(text: str):
    vocabulary = ["paracetamol", "metformin", "amoxicillin", "atorvastatin", "omeprazole", "amlodipine", "ibuprofen", "azithromycin"]
    lowered = text.lower()
    found = [name for name in vocabulary if re.search(rf"\b{re.escape(name)}\b", lowered)]
    return ", ".join(found) if found else None
