"""Model loading and inference helpers."""
from pathlib import Path
import os
import joblib
import numpy as np
from ml.features import extract_beat_features
from ml.preprocessing import CLASS_NAMES

MODEL_DIR = Path(os.getenv("MODEL_DIR", "ml/saved_models"))
DISCLAIMER = "Research prototype only. Not for diagnosis, triage, emergency use, or treatment decisions."

def predict_random_forest(samples: list[float]) -> dict:
    artifact = MODEL_DIR / "random_forest.joblib"
    if not artifact.exists():
        raise FileNotFoundError("Random Forest model is not trained. Run ml.train_rf first.")
    model = joblib.load(artifact)
    features = extract_beat_features(np.asarray(samples, dtype=np.float32).reshape(1, -1))
    scores = model.predict_proba(features)[0]
    classes = model.classes_
    probabilities = {str(label): float(score) for label, score in zip(classes, scores)}
    predicted = str(classes[int(np.argmax(scores))])
    return {"predicted_class": predicted, "probabilities": probabilities,
            "model": "random_forest", "disclaimer": DISCLAIMER}
