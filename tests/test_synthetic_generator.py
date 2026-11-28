from scripts.generate_synthetic_corpus import TEMPLATES, generate_records
from scripts.train_classifier import train_model


def test_generator_is_deterministic_and_covers_all_labels():
    first = generate_records(seed=77)
    second = generate_records(seed=77)
    assert first == second
    assert {record["label"] for record in first} == set(TEMPLATES)
    assert all(record["synthetic"] is True for record in first)


def test_generator_creates_multiple_layout_groups_per_label():
    records = generate_records()
    for label in TEMPLATES:
        groups = {record["group_id"] for record in records if record["label"] == label}
        assert len(groups) >= 4


def test_synthetic_corpus_runs_through_group_aware_training(tmp_path):
    records = generate_records()
    report = train_model(records, tmp_path / "synthetic-model.joblib", tmp_path / "metrics.json")
    assert report["group_overlap_count"] == 0
    assert report["document_count"] == len(records)
    assert len(report["class_labels"]) == len(TEMPLATES)
    assert "not established" in report["warning"]

from scripts.generate_synthetic_corpus import generate_records
from scripts.train_classifier import train_model
from medluna.classifier import classify_document_with_metadata


def test_optional_local_model_can_be_used_for_routing(tmp_path):
    records = generate_records()
    model_path = tmp_path / "model.joblib"
    train_model(records, model_path)
    result = classify_document_with_metadata(
        "LABORATORY INVESTIGATION Specimen: synthetic sample Haemoglobin: 13.4 g/dL",
        model_path=str(model_path),
    )
    assert result["method"] == "experimental_local_ml_model"
    assert result["label"] == "laboratory_report"
    assert 0 <= result["score"] <= 1
    assert "not calibrated" in result["note"]


def test_missing_configured_model_falls_back_to_keyword_baseline(tmp_path):
    result = classify_document_with_metadata(
        "PRESCRIPTION tablet dosage after food",
        model_path=str(tmp_path / "missing.joblib"),
    )
    assert result["label"] == "prescription"
    assert result["method"] == "keyword_fallback"
    assert "not found" in result["note"]


def test_default_routing_remains_keyword_only(monkeypatch):
    monkeypatch.delenv("MEDLUNA_CLASSIFIER_MODEL", raising=False)
    result = classify_document_with_metadata("CHIEF COMPLAINT clinical note")
    assert result["method"] == "keyword_baseline"
    assert result["label"] == "clinical_note"
