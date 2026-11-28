"""Evidence-linked extraction of selected medical-document fields.

This is a conservative pattern-based research baseline, not clinical NLP.
Extracted values must be checked against the original document.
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
STRENGTH_RE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:mcg|µg|mg|g|ml|mL)(?:\s*/\s*\d+(?:\.\d+)?\s*(?:ml|mL))?\b", re.I)
DOSE_RE = re.compile(r"\b(?:\d+(?:\.\d+)?\s*(?:tablets?|tabs?|capsules?|caps?|ml|drops?|puffs?|units?)|one|two)\b", re.I)
FREQUENCY_PATTERNS = [
    r"\b(?:once|twice|thrice)\s+daily\b|\b(?:once|twice)\s+a\s+day\b",
    r"\b(?:OD|BD|BID|TDS|TID|QID|QHS|HS|SOS|PRN)\b",
    r"\b\d+\s*[-–]\s*\d+\s*[-–]\s*\d+\b",
    r"\bevery\s+\d+\s+hours?\b",
]
DURATION_RE = re.compile(r"\b(?:for\s+)?(?P<duration>\d+\s*(?:days?|weeks?|months?))\b", re.I)
ROUTE_RE = re.compile(r"\b(oral|orally|by mouth|intravenous|IV|intramuscular|IM|topical|inhaled|inhalation|subcutaneous|SC)\b", re.I)

def _find(pattern: str, text: str):
    match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return match.group(1).strip() if match else None

def _lab_observations(text: str) -> list[dict]:
    observations = []
    lines = [(line_number, line.strip()) for line_number, line in enumerate(text.splitlines(), start=1) if line.strip()]
    number_re = re.compile(
        r"(?P<value>[-+]?\d+(?:[.,]\d+)?)\s*(?P<unit>mg/dl|g/dl|g/l|mmol/l|%|10\^?3/?(?:µl|ul|cumm)|10\^?6/?(?:µl|ul))?",
        re.I,
    )
    for field, (label_pattern, default_unit) in LAB_PATTERNS.items():
        for index, (line_number, line) in enumerate(lines):
            label_match = re.search(label_pattern, line, re.I)
            if not label_match:
                continue
            remainder = line[label_match.end():]
            match = number_re.search(remainder)
            evidence_lines = [line]
            if not match and index + 1 < len(lines):
                next_line_number, next_line = lines[index + 1]
                match = number_re.search(next_line)
                if match:
                    evidence_lines.append(next_line)
            if match:
                observations.append({
                    "field": field,
                    "value": match.group("value").replace(",", "."),
                    "unit": match.group("unit") or default_unit,
                    "source": " | ".join(evidence_lines)[:320],
                    "line": line_number,
                    "value_line": line_number if len(evidence_lines) == 1 else next_line_number,
                })
                break
    return observations

def _medication_extractions(text: str) -> list[dict]:
    """Extract visible prescription attributes for a small known-drug vocabulary."""
    results = []
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        for name in MEDICATIONS:
            if not re.search(rf"\b{re.escape(name)}\b", line, re.I):
                continue
            strength = STRENGTH_RE.search(line)
            dose = DOSE_RE.search(line)
            frequency = next((re.search(pattern, line, re.I) for pattern in FREQUENCY_PATTERNS if re.search(pattern, line, re.I)), None)
            duration = DURATION_RE.search(line)
            route = ROUTE_RE.search(line)
            results.append({
                "name": name,
                "strength": strength.group(0) if strength else None,
                "dose": dose.group(0) if dose else None,
                "frequency": frequency.group(0) if frequency else None,
                "duration": duration.group("duration") if duration else None,
                "route": route.group(0) if route else None,
                "source": line[:320],
                "line": line_number,
            })
    return results

def extract_fields(text: str) -> dict:
    age = _find(r"\b(?:age|aged)\s*[:\-]?\s*(\d{1,3})\s*(?:years?|yrs?)?\b", text)
    date = _find(r"\b(?:date|report\s*date|collection\s*date|visit\s*date)\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})", text)
    patient_id = _find(r"\b(?:patient\s*id|uhid|mrn|record\s*no)\s*[:#\-]?\s*([A-Z0-9\-/]+)", text)
    bp = _find(r"\b(?:bp|blood\s+pressure)\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})", text)
    medications = _medication_extractions(text)
    medication_names = list(dict.fromkeys(item["name"] for item in medications))
    return {
        "age_years": age,
        "document_date": date,
        "patient_identifier_detected": bool(patient_id),
        "blood_pressure": bp,
        "lab_observations": _lab_observations(text),
        "medication_mentions": medication_names,
        "medication_extractions": medications,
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
        matched = next((key for key, pattern in headings.items() if re.fullmatch(rf"\s*(?:{pattern})\s*[:\-]?\s*", clean, re.I)), None)
        if matched:
            active = matched
            found.setdefault(active, [])
        elif active:
            found[active].append(clean)
    return {key: " ".join(value)[:1200] for key, value in found.items() if value}
