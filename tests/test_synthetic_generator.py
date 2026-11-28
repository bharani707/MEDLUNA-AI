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
