"""Train an experimental document-type classifier with group-aware holdout."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline

from scripts.validate_dataset import load_jsonl, validate_records

def choose_group_split(records, test_size=0.25, random_state=42, attempts=200):
    texts = [record["text"] for record in records]
    labels = [record["label"] for record in records]
    groups = [record["group_id"] for record in records]
    splitter = GroupShuffleSplit(n_splits=attempts, test_size=test_size, random_state=random_state)
    all_labels = set(labels)
    for train_idx, test_idx in splitter.split(texts, labels, groups):
        if {labels[i] for i in train_idx} == all_labels and {labels[i] for i in test_idx} == all_labels:
            return train_idx, test_idx
    raise ValueError("Could not create a group-aware split containing every label in both sets. Add more distinct groups per label or review class balance.")

def train_model(records, model_path: Path, report_path: Path | None = None):
    errors = validate_records(records)
    if errors:
        raise ValueError("Dataset validation failed:\n- " + "\n- ".join(errors))
    present_labels = {record["label"] for record in records}
    if len(present_labels) < 2:
        raise ValueError("At least two document categories are required.")
    train_idx, test_idx = choose_group_split(records)
    x_train = [records[i]["text"] for i in train_idx]
    y_train = [records[i]["label"] for i in train_idx]
    x_test = [records[i]["text"] for i in test_idx]
    y_test = [records[i]["label"] for i in test_idx]
    train_groups = {records[i]["group_id"] for i in train_idx}
    test_groups = {records[i]["group_id"] for i in test_idx}
    if train_groups & test_groups:
        raise AssertionError("Group leakage detected between train and test partitions.")
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=1, strip_accents="unicode", sublinear_tf=True)),
        ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)),
    ])
    pipeline.fit(x_train, y_train)
    predictions = pipeline.predict(x_test)
    labels = sorted(present_labels)
    report = {
        "document_count": len(records),
        "train_document_count": len(train_idx),
        "test_document_count": len(test_idx),
        "class_labels": labels,
        "group_overlap_count": len(train_groups & test_groups),
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "classification_report": classification_report(y_test, predictions, labels=labels, output_dict=True, zero_division=0),
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=labels).tolist(),
        "warning": "Experimental holdout metrics only. Dataset quality, representativeness, annotation agreement, external validity, and clinical safety are not established.",
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"pipeline": pipeline, "labels": labels, "model_type": "TF-IDF + LogisticRegression", "research_only": True}, model_path)
    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="Local, validated JSONL annotation corpus.")
    parser.add_argument("--model-out", type=Path, default=ROOT / "models/document_classifier.joblib")
    parser.add_argument("--report-out", type=Path, default=ROOT / "reports/document_classifier_metrics.json")
    args = parser.parse_args()
    records = load_jsonl(args.dataset)
    report = train_model(records, args.model_out, args.report_out)
    print(json.dumps(report, indent=2))
    print(f"\nSaved experimental model to: {args.model_out}")
    print("Do not use model predictions for patient-care decisions.")

if __name__ == "__main__":
    main()
