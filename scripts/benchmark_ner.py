"""Evaluate a local fine-tuned NER model against explicit gold spans."""
import argparse
import json
from pathlib import Path
from medluna.transformer_ner import extract_entities

def metrics(gold, predicted):
    a, b = set(gold), set(predicted)
    tp = len(a & b)
    precision = tp / len(b) if b else 0.0
    recall = tp / len(a) if a else 0.0
    return {"precision": precision, "recall": recall,
            "f1": 2*precision*recall/(precision+recall) if precision+recall else 0.0,
            "gold_count": len(a), "predicted_count": len(b)}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--dataset", required=True)
    args = parser.parse_args()
    rows = json.loads(Path(args.dataset).read_text(encoding="utf-8"))
    gold, predicted = [], []
    for i, row in enumerate(rows):
        result = extract_entities(row["text"], args.model)
        if result["status"] != "experimental":
            raise SystemExit("Model inference failed: " + result["status"])
        for entity in row["entities"]:
            gold.append((i, entity["start"], entity["end"], entity["label"]))
        for entity in result["entities"]:
            predicted.append((i, entity["start"], entity["end"], entity["label"]))
    print(json.dumps({"metrics": metrics(gold, predicted),
        "warning": "Dataset-specific exact span metrics; not clinical validation."}, indent=2))

if __name__ == "__main__":
    main()
