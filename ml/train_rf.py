"""Train/evaluate Random Forest with record-disjoint train/test partitions."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from ml.features import extract_beat_features
from ml.preprocessing import CLASS_NAMES


def train(dataset: str, model_dir: str, test_size: float = 0.2, seed: int = 42):
    data = np.load(dataset, allow_pickle=False)
    X, y, groups = data["X"], data["y"].astype(str), data["record"].astype(str)
    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
    train_idx, test_idx = next(splitter.split(X, y, groups))
    if set(groups[train_idx]) & set(groups[test_idx]):
        raise RuntimeError("Record leakage detected")
    features = extract_beat_features(X)
    model = make_pipeline(StandardScaler(), RandomForestClassifier(
        n_estimators=300, class_weight="balanced_subsample",
        min_samples_leaf=2, random_state=seed, n_jobs=-1))
    model.fit(features[train_idx], y[train_idx])
    pred = model.predict(features[test_idx])
    report = classification_report(y[test_idx], pred, labels=list(CLASS_NAMES),
                                   output_dict=True, zero_division=0)
    result = {"macro_f1": f1_score(y[test_idx], pred, average="macro"),
              "confusion_matrix": confusion_matrix(y[test_idx], pred, labels=list(CLASS_NAMES)).tolist(),
              "classes": list(CLASS_NAMES), "report": report,
              "train_records": sorted(set(groups[train_idx])),
              "test_records": sorted(set(groups[test_idx])),
              "n_train": int(len(train_idx)), "n_test": int(len(test_idx))}
    out = Path(model_dir); out.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, out / "random_forest.joblib")
    (out / "random_forest_metrics.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({"macro_f1": result["macro_f1"], "n_train": result["n_train"], "n_test": result["n_test"]}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="ml/data/processed/mitbih_beats.npz")
    p.add_argument("--model-dir", default="ml/saved_models")
    p.add_argument("--test-size", type=float, default=0.2)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args()
    train(a.dataset, a.model_dir, a.test_size, a.seed)
