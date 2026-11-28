"""Evidence-linked extraction of selected medical-document fields.

This is a conservative pattern-based research baseline, not clinical NLP.
Every detected value remains unverified and must be checked against the source.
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
PAGE_MARKER_RE = re.compile(r"^\s*\[Page\s+(\d+)\]\s*$", re.I)


def _find(pattern: str, text: str):
    match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return match.group(1).strip() if match else None


def _source_lines(text: str) -> list[dict]:
    """Retain global and page-local line numbers from parser page markers."""
    result = []
    page_number = None
    page_line = 0
    for global_line, raw in enumerate(text.splitlines(), start=1):
        marker = PAGE_MARKER_RE.match(raw)
        if marker:
            page_number = int(marker.group(1))
            page_line = 0
            continue
        page_line += 1
        if raw.strip():
            result.append({
                "line": global_line,
                "page_number": page_number,
                "page_line": page_line if page_number is not None else None,
                "text": raw.strip(),
            })
    return result


def _lab_observations(text: str) -> list[dict]:
    observations = []
    lines = _source_lines(text)
    number_re = re.compile(
        r"(?P<value>[-+]?\d+(?:[.,]\d+)?)\s*(?P<unit>mg/dl|g/dl|g/l|mmol/l|%|10\^?3/?(?:µl|ul|cumm)|10\^?6/?(?:µl|ul))?",
        re.I,
    )
    for field, (label_pattern, default_unit) in LAB_PATTERNS.items():
        for index, item in enumerate(lines):
            label_match = re.search(label_pattern, item["text"], re.I)
            if not label_match:
                continue
            remainder = item["text"][label_match.end():]
            match = number_re.search(remainder)
            evidence = [item]
            evidence_type = "same_line"
            if not match and index + 1 < len(lines):
                candidate = lines[index + 1]
                # Do not consume the next named laboratory result as this field's value.
                next_is_label = any(re.search(pattern, candidate["text"], re.I) for pattern, _ in LAB_PATTERNS.values())
                if not next_is_label and candidate["page_number"] == item["page_number"]:
                    match = number_re.search(candidate["text"])
                    if match:
                        evidence.append(candidate)
                        evidence_type = "next_nonempty_line"
            if match:
                observations.append({
                    "field": field,
                    "value": match.group("value").replace(",", "."),
                    "unit": match.group("unit") or default_unit,
                    "unit_inferred": match.group("unit") is None,
                    "source": " | ".join(row["text"] for row in evidence)[:320],
                    "line": item["line"],
                    "value_line": evidence[-1]["line"],
                    "page_number": item["page_number"],
                    "page_line": item["page_line"],
                    "value_page_number": evidence[-1]["page_number"],
                    "value_page_line": evidence[-1]["page_line"],
                    "evidence_type": evidence_type,
                    "review_status": "needs_human_verification",
                })
                break
    return observations


def _medication_extractions(text: str) -> list[dict]:
    """Extract visible prescription attributes for a small known-drug vocabulary."""
    results = []
    for item in _source_lines(text):
        line = item["text"]
        mentions = sorted((m.start(), name) for name in MEDICATIONS for m in re.finditer(rf"\b{re.escape(name)}\b", line, re.I))
        for index, (start, name) in enumerate(mentions):
            end = mentions[index + 1][0] if index + 1 < len(mentions) else len(line)
            segment = line[start:end]
            strength = STRENGTH_RE.search(segment)
            dose = DOSE_RE.search(segment)
            frequency = next((re.search(pattern, segment, re.I) for pattern in FREQUENCY_PATTERNS if re.search(pattern, segment, re.I)), None)
            duration = DURATION_RE.search(segment)
            route = ROUTE_RE.search(segment)
            results.append({
                "name": name,
                "strength": strength.group(0) if strength else None,
                "dose": dose.group(0) if dose else None,
                "frequency": frequency.group(0) if frequency else None,
                "duration": duration.group("duration") if duration else None,
                "route": route.group(0) if route else None,
                "source": line[:320],
                "line": item["line"],
                "page_number": item["page_number"],
                "page_line": item["page_line"],
                "review_status": "needs_human_verification",
            })
    return results


def _field_evidence(text: str) -> dict:
    patterns = {
        "age_years": (r"\b(?:age|aged)\s*[:\-]?\s*(\d{1,3})\s*(?:years?|yrs?)?\b", "Age"),
        "document_date": (r"\b(?:date|report\s*date|collection\s*date|visit\s*date)\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})", "Date"),
        "patient_identifier_detected": (r"\b(?:patient\s*id|uhid|mrn|record\s*no)\s*[:#\-]?\s*([A-Z0-9\-/]+)", "Patient identifier"),
        "blood_pressure": (r"\b(?:bp|blood\s+pressure)\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})", "Blood pressure"),
    }
    lines = _source_lines(text)
    result = {}
    for field, (pattern, label) in patterns.items():
        match = re.search(pattern, text, re.I)
        if not match:
            continue
        absolute_line = text[:match.start()].count("\n") + 1
        source_line = next((row for row in lines if row["line"] == absolute_line), None)
        result[field] = {
            "value": True if field == "patient_identifier_detected" else match.group(1),
            "source": "[Identifier redacted]" if field == "patient_identifier_detected" else (source_line["text"][:320] if source_line else label),
            "line": absolute_line,
            "page_number": source_line["page_number"] if source_line else None,
            "page_line": source_line["page_line"] if source_line else None,
            "review_status": "needs_human_verification",
        }
    return result


def extract_fields(text: str) -> dict:
    evidence = _field_evidence(text)
    age = evidence.get("age_years", {}).get("value")
    date = evidence.get("document_date", {}).get("value")
    patient_id = evidence.get("patient_identifier_detected", {}).get("value", False)
    bp = evidence.get("blood_pressure", {}).get("value")
    medications = _medication_extractions(text)
    medication_names = list(dict.fromkeys(item["name"] for item in medications))
    return {
        "age_years": age,
        "document_date": date,
        "patient_identifier_detected": bool(patient_id),
        "blood_pressure": bp,
        "field_evidence": evidence,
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
        if not clean or PAGE_MARKER_RE.match(clean):
            continue
        matched = next((key for key, pattern in headings.items() if re.fullmatch(rf"\s*(?:{pattern})\s*[:\-]?\s*", clean, re.I)), None)
        if matched:
            active = matched
            found.setdefault(active, [])
        elif active:
            found[active].append(clean)
    return {key: " ".join(value)[:1200] for key, value in found.items() if value}
