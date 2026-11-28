"""Small synthetic-corpus document classifier; demonstration only."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

_TRAINING = {
    "laboratory_report": [
        "complete blood count hemoglobin white blood cell platelet count reference range result",
        "laboratory investigation glucose hba1c cholesterol creatinine specimen result",
        "test report analyte observed value units biological reference interval",
        "blood test pathology report serum level fasting glucose",
    ],
    "prescription": [
        "prescription medicine tablet take twice daily dosage pharmacy",
        "Rx medication dose route frequency duration refills",
        "doctor prescribed capsule after food for five days",
        "drug name strength instructions dispense pharmacy signature",
    ],
    "discharge_summary": [
        "discharge summary admitted hospital diagnosis treatment course discharged advice",
        "hospital admission discharge date condition at discharge follow up",
        "patient was treated during stay and discharged with medications",
        "final diagnosis procedures hospital course discharge instructions",
    ],
    "clinical_note": [
        "clinical progress note chief complaint history examination assessment plan",
        "patient reports symptoms physical examination clinical impression",
        "SOAP note subjective objective assessment plan",
        "follow up visit vital signs review of systems",
    ],
    "referral_letter": [
        "referral letter referred to specialist for further evaluation",
        "dear consultant please assess this patient and provide specialist opinion",
        "refer patient to cardiology department for consultation",
        "reason for referral specialist review attached clinical details",
    ],
}

def _build_pipeline():
    texts, labels = [], []
    for label, examples in _TRAINING.items():
        texts.extend(examples)
        labels.extend([label] * len(examples))
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True, sublinear_tf=True)),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)),
    ])
    model.fit(texts, labels)
    return model

_MODEL = _build_pipeline()

def classify_document(text: str) -> tuple[str, float]:
    if not text.strip():
        return "unknown", 0.0
    probabilities = _MODEL.predict_proba([text])[0]
    index = int(probabilities.argmax())
    return str(_MODEL.classes_[index]), float(probabilities[index])
