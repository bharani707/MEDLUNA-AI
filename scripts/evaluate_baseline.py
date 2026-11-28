"""Reproducible exact-match evaluation for a small annotated JSON dataset.

This reports software-baseline metrics only. Synthetic examples are smoke tests,
not clinical validation or evidence of real-world accuracy.
"""
import argparse
import json
import sys
from pathlib import Path

# Make the repository package importable when this file is run as a script.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from medluna.classifier import classify_document
from medluna.extractor import extract_fields


def precision_recall_f1(expected: set, predicted: set) -> dict:
    true_positive = len(expected & predicted)
    false_positive = len(predicted - expected)
    false_negative = len(expected - predicted)
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def evaluate_cases(cases: list[dict]) -> dict:
    category_correct = 0
    category_total = 0
    expected_labs, predicted_labs = set(), set()
    expected_meds, predicted_meds = set(), set()
    for case in cases:
        text = case["text"]
        predicted_category, _ = classify_document(text)
        category_total += 1
        category_correct += predicted_category == case["expected_category"]

        fields = extract_fields(text)
        for item in case.get("expected_lab_observations", []):
            expected_labs.add((case["id"], item["field"], str(item["value"])))
        for item in fields["lab_observations"]:
            predicted_labs.add((case["id"], item["field"], str(item["value"])))

        for name in case.get("expected_medications", []):
            expected_meds.add((case["id"], name.lower()))
        for name in fields["medication_mentions"]:
            predicted_meds.add((case["id"], name.lower()))

    return {
        "document_count": len(cases),
        "document_type_accuracy": round(category_correct / category_total, 4) if category_total else 0.0,
        "lab_observation_exact_match": precision_recall_f1(expected_labs, predicted_labs),
        "medication_name_exact_match": precision_recall_f1(expected_meds, predicted_meds),
        "warning": "Metrics on synthetic or small convenience data are not clinical validation and must not be presented as real-world accuracy.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="JSON file containing annotated document cases")
    args = parser.parse_args()
    data = json.loads(args.dataset.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise SystemExit("Dataset must be a JSON array of annotated cases.")
    required = {"id", "text", "expected_category"}
    for index, case in enumerate(data):
        if not required.issubset(case):
            raise SystemExit(f"Case {index} is missing required keys: {sorted(required - set(case))}")
    print(json.dumps(evaluate_cases(data), indent=2))


if __name__ == "__main__":
    main()
