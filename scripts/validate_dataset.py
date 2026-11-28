"""Validate local JSONL annotation data before any model fitting."""
import argparse
import json
import re
import sys
from pathlib import Path

LABELS = {
    "laboratory_report", "prescription", "discharge_summary",
    "clinical_note", "referral_letter", "unclassified",
}
REQUIRED = {"document_id", "group_id", "text", "label"}
SENSITIVE_PATTERNS = {
    "email-like value": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "phone-like value": re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)"),
    "12-digit identifier-like value": re.compile(r"(?<!\d)\d{12}(?!\d)"),
}


def validate_records(records: list[dict]) -> list[str]:
    errors = []
    seen_ids = set()
    seen_pairs = set()
    label_groups = {}
    for line_number, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            errors.append(f"Line {line_number}: each JSONL item must be an object.")
            continue
        missing = REQUIRED - record.keys()
        if missing:
            errors.append(f"Line {line_number}: missing keys {', '.join(sorted(missing))}.")
            continue

        document_id = record["document_id"]
        group_id = record["group_id"]
        text = record["text"]
        label = record["label"]

        if not isinstance(document_id, str) or not document_id.strip():
            errors.append(f"Line {line_number}: document_id must be a non-empty string.")
            continue
        if not isinstance(group_id, str) or not group_id.strip():
            errors.append(f"Line {line_number}: group_id must be a non-empty string.")
            continue
        document_id = document_id.strip()
        group_id = group_id.strip()
        if document_id in seen_ids:
            errors.append(f"Line {line_number}: duplicate document_id {document_id!r}.")
        seen_ids.add(document_id)

        if not isinstance(text, str) or len(text.strip()) < 20:
            errors.append(f"Line {line_number}: text must contain at least 20 characters.")
            continue
        if not isinstance(label, str) or label not in LABELS:
            errors.append(f"Line {line_number}: unsupported label; expected one of {', '.join(sorted(LABELS))}.")
        else:
            label_groups.setdefault(label, set()).add(group_id)

        pair = (group_id, text.strip())
        if pair in seen_pairs:
            errors.append(f"Line {line_number}: duplicate text within the same group.")
        seen_pairs.add(pair)
        for description, pattern in SENSITIVE_PATTERNS.items():
            if pattern.search(text):
                errors.append(f"Line {line_number}: possible {description}; remove identifiers and re-check locally.")

    for label, groups in sorted(label_groups.items()):
        if len(groups) < 2:
            errors.append(f"Label {label!r} has only {len(groups)} distinct group(s); at least 2 are needed for a group-aware split.")
    return errors


def load_jsonl(path: Path) -> list[dict]:
    records = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        try:
            records.append(json.loads(raw))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Line {line_number}: invalid JSON ({exc.msg}).") from exc
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="Local JSONL annotation file; do not commit patient data.")
    args = parser.parse_args()
    try:
        records = load_jsonl(args.dataset)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
    errors = validate_records(records)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print(f"Dataset structure valid: {len(records)} records across {len({r['label'] for r in records})} labels.")
    print("Privacy reminder: automated checks cannot guarantee de-identification. Review records manually.")


if __name__ == "__main__":
    main()
