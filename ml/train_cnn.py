"""Train a 1D-CNN with record-disjoint holdout; TensorFlow is optional."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.preprocessing import LabelEncoder
from sklearn.utils.class_weight import compute_class_weight
from ml.preprocessing import CLASS_NAMES


def train(dataset: str, model_dir: str, epochs: int = 30, seed: int = 42):
    import tensorflow as tf
    tf.keras.utils.set_random_seed(seed)
    data = np.load(dataset, allow_pickle=False)
    X, y, groups = data["X"].astype("float32"), data["y"].astype(str), data["record"].astype(str)
    split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
    tr, te = next(split.split(X, y, groups))
    if set(groups[tr]) & set(groups[te]):
        raise RuntimeError("Record leakage detected")
    encoder = LabelEncoder().fit(list(CLASS_NAMES))
    ytr, yte = encoder.transform(y[tr]), encoder.transform(y[te])
    X = X[..., None]
    weights = compute_class_weight(class_weight="balanced", classes=np.unique(ytr), y=ytr)
    class_weights = {int(k): float(v) for k, v in zip(np.unique(ytr), weights)}
    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(X.shape[1], 1)),
        tf.keras.layers.Conv1D(32, 5, padding="same", activation="relu"),
        tf.keras.layers.BatchNormalization(), tf.keras.layers.MaxPooling1D(2),
        tf.keras.layers.Conv1D(64, 5, padding="same", activation="relu"),
        tf.keras.layers.BatchNormalization(), tf.keras.layers.MaxPooling1D(2),
        tf.keras.layers.Conv1D(128, 3, padding="same", activation="relu"),
        tf.keras.layers.BatchNormalization(), tf.keras.layers.GlobalAveragePooling1D(),
        tf.keras.layers.Dropout(0.3), tf.keras.layers.Dense(len(encoder.classes_), activation="softmax")
    ])
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    callbacks = [tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True),
                 tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", patience=2, factor=0.5)]
    model.fit(X[tr], ytr, validation_split=0.15, epochs=epochs, batch_size=128,
              class_weight=class_weights, callbacks=callbacks, verbose=2)
    pred = np.argmax(model.predict(X[te], verbose=0), axis=1)
    report = classification_report(yte, pred, labels=np.arange(len(encoder.classes_)),
                                   target_names=encoder.classes_, output_dict=True, zero_division=0)
    result = {"macro_f1": float(f1_score(yte, pred, average="macro")),
              "confusion_matrix": confusion_matrix(yte, pred).tolist(),
              "classes": encoder.classes_.tolist(), "report": report,
              "train_records": sorted(set(groups[tr])), "test_records": sorted(set(groups[te]))}
    out = Path(model_dir); out.mkdir(parents=True, exist_ok=True)
    model.save(out / "ecg_cnn.keras")
    (out / "cnn_metrics.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({"macro_f1": result["macro_f1"]}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="ml/data/processed/mitbih_beats.npz")
    p.add_argument("--model-dir", default="ml/saved_models")
    p.add_argument("--epochs", type=int, default=30)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args()
    train(a.dataset, a.model_dir, a.epochs, a.seed)
