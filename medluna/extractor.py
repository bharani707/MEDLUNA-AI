"""Evidence-linked extraction of common document fields and lab observations.

Patterns are intentionally conservative. Every extracted result includes a source
snippet so a human can verify it against the uploaded document.
"""
import re

LAB_PATTERNS = {
    "hemoglobin": (r"\b(?:haemoglobin|hemoglobin|hb)\b", "g/dL"),
    "fasting_glucose": (r"\b(?:fasting\s+)?(?:blood\s+)?glucose\b", "mg/dL"),
    "hba1c": (r"\bhba1c\b|\bglycated\s+haemoglobin\b", "%"),
    "total_cholesterol": (r"\btotal\s+cholesterol\b", "mg/dL"),
    "hdl_cholesterol": (r"\bhdl(?:\s+cholesterol)?\b", "mg/dL"),
    "ldl_cholesterol": (r"\bldl(?:\s+cholesterol)?\b", "mg/dL"),
    "triglycerides": (r"\btriglycerides?\b", "mg/dL"),
    "creatinine": (r"\bserum\s+creatinine\b|\bcreatinine\b", "mg/dL"),
    "urea": (r"\b(?:blood\s+)?urea\b", "mg/dL"),
    "platelet_count": (r"\bplatelet\s+count\b|\bplatelets\b", "cells/µL"),
    "wbc_count": (r"\b(?:total\s+)?(?:white\s+blood\s+cell|wbc)\s+count\b", "cells/µL"),
    "rbc_count": (r"\bred\s+blood\s+cell\s+count\b|\brbc\s+count\b", "million/µL"),
}
MEDICATIONS = [
    "paracetamol", "acetaminophen", "metformin", "amoxicillin", "atorvastatin",
    "omeprazole", "amlodipine", "ibuprofen", "azithromycin", "cetirizine",
    "pantoprazole", "losartan", "insulin", "doxycycline", "ciprofloxacin",
]

def _find(pattern: str, text: str):
    match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return match.group(1).strip() if match else None

def _lab_observations(text: str) -> list[dict]:
    observations = []
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for field, (label_pattern, default_unit) in LAB_PATTERNS.items():
        for index, line in enumerate(lines):
            if not re.search(label_pattern, line, re.IGNORECASE):
                continue
            # Prefer a value on the same line; allow table-like label/value next line.
            label_match = re.search(label_pattern, line, re.IGNORECASE)
            # Search after the label so digits inside names such as HbA1c
            # cannot be mistaken for the measured result.
            remainder = line[label_match.end():] if label_match else line
            candidate = remainder
            if not re.search(r"[-+]?\d+(?:[.,]\d+)?", candidate) and index + 1 < len(lines):
                candidate = lines[index + 1]
            match = re.search(
                r"(?P<value>[-+]?\d+(?:[.,]\d+)?)\s*(?P<unit>mg/dl|g/dl|g/l|mmol/l|%|10\^?3/?(?:µl|ul|cumm)|10\^?6/?(?:µl|ul))?",
                candidate, re.IGNORECASE
            )
            if match:
                raw = match.group("value").replace(",", ".")
                unit = match.group("unit") or default_unit
                observations.append({
                    "field": field, "value": raw, "unit": unit,
                    "source": line[:240] if remainder else candidate[:240], "line": index + 1,
                })
                break
    return observations

def extract_fields(text: str) -> dict:
    age = _find(r"\b(?:age|aged)\s*[:\-]?\s*(\d{1,3})\s*(?:years?|yrs?)?\b", text)
    date = _find(r"\b(?:date|report\s*date|collection\s*date|visit\s*date)\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})", text)
    patient_id = _find(r"\b(?:patient\s*id|uhid|mrn|record\s*no)\s*[:#\-]?\s*([A-Z0-9\-/]+)", text)
    bp = _find(r"\b(?:bp|blood\s+pressure)\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})", text)
    medication_hits = [name for name in MEDICATIONS if re.search(rf"\b{re.escape(name)}\b", text, re.IGNORECASE)]
    return {
        "age_years": age,
        "document_date": date,
        "patient_identifier_detected": bool(patient_id),
        "blood_pressure": bp,
        "lab_observations": _lab_observations(text),
        "medication_mentions": medication_hits,
    }

def extract_sections(text: str) -> dict[str, str]:
    headings = {
        "chief_complaint": r"chief complaint|presenting complaint",
        "history": r"history of present illness|medical history|patient history",
        "examination": r"physical examination|clinical examination",
        "diagnosis": r"diagnosis|impression|assessment",
        "investigations": r"investigations|laboratory results|test results",
        "treatment": r"treatment|management|medications",
        "discharge_advice": r"discharge advice|follow.?up|recommendations",
    }
    lines = text.splitlines()
    found = {}
    active = None
    for line in lines:
        clean = line.strip()
        if not clean:
            continue
        matched = next((key for key, pattern in headings.items() if re.fullmatch(rf"\s*(?:{pattern})\s*[:\-]?\s*", clean, re.IGNORECASE)), None)
        if matched:
            active = matched
            found.setdefault(active, [])
        elif active:
            found[active].append(clean)
    return {key: " ".join(value)[:1200] for key, value in found.items() if value}
