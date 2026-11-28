"""Data-quality checks only; no clinical reference-range interpretation."""

def review_fields(fields: dict) -> list[str]:
    flags = []
    age = fields.get("age_years")
    if age is not None:
        try:
            if not 0 <= int(age) <= 120:
                flags.append("Age is outside the prototype's basic plausibility check. Verify the source.")
        except (ValueError, TypeError):
            flags.append("Age could not be parsed as an integer. Verify the source.")
    for item in fields.get("lab_observations", []):
        try:
            if float(item["value"]) < 0:
                flags.append(f"{item['field'].replace('_', ' ').title()} has a negative extracted value. Check OCR and source.")
        except (ValueError, TypeError, KeyError):
            flags.append("A laboratory value could not be parsed. Verify the source.")
        if not item.get("source"):
            flags.append(f"{item.get('field', 'A field')} has no source evidence attached.")
    bp = fields.get("blood_pressure")
    if bp:
        try:
            systolic, diastolic = [int(x.strip()) for x in bp.split("/")]
            if not (40 <= systolic <= 300 and 20 <= diastolic <= 200):
                flags.append("Blood pressure format/value triggered a basic parsing check. Verify the source.")
        except (ValueError, TypeError):
            flags.append("Blood pressure could not be parsed. Verify the source.")
    return flags or ["No basic data-quality flags were triggered. This does not mean the values are medically normal or correct."]
