"""Basic extraction-quality checks, not clinical reference-range interpretation."""

def review_fields(fields: dict) -> list[str]:
    flags = []
    age = fields.get("age_years")
    if age is not None:
        try:
            if not 0 <= int(age) <= 120:
                flags.append("Age value is outside the prototype's basic plausibility check; verify it against the source.")
        except ValueError:
            flags.append("Age could not be parsed as an integer; verify the source.")
    for key in ("hemoglobin", "glucose", "hba1c", "total_cholesterol"):
        raw = fields.get(key)
        if raw is not None:
            try:
                value = float(raw)
                if value < 0:
                    flags.append(f"{key.replace('_', ' ').title()} is negative; check OCR and source formatting.")
            except ValueError:
                flags.append(f"{key.replace('_', ' ').title()} could not be parsed as a number.")
    bp = fields.get("blood_pressure")
    if bp and "/" not in bp:
        flags.append("Blood pressure format could not be verified.")
    if not flags:
        flags.append("No basic parsing or plausibility flags were triggered. This does not mean the result is medically normal.")
    return flags
