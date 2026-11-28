import pytest
from pathlib import Path
from scripts.validate_dataset import validate_records
from scripts.train_classifier import train_model

def make_records():
    examples = {
        "laboratory_report": [
            "Laboratory blood test report with hemoglobin glucose and specimen values.",
            "Clinical pathology laboratory report with measured blood count and test results.",
            "Biochemistry laboratory report showing lipid profile and reference ranges.",
            "Complete blood count laboratory findings with platelet and white cell results.",
        ],
        "prescription": [
            "Prescription medication order with tablets dosage and refill instructions.",
            "Doctor prescription for oral capsules with medicine schedule and dosage.",
            "Medication prescription listing tablet strength and instructions after food.",
            "Pharmacy prescription order with medicine frequency and treatment duration.",
        ],
        "discharge_summary": [
            "Hospital discharge summary describing admission hospital course and discharge advice.",
            "Patient discharged after inpatient stay with discharge summary and follow up.",
            "Discharge report records hospital treatment course and discharge date.",
            "Inpatient discharge summary with final hospital course and recommendations.",
        ],
    }
    return [
        {"document_id": f"{label}-{i}", "group_id": f"{label}-group-{i}", "text": text, "label": label}
        for label, texts in examples.items() for i, text in enumerate(texts)
    ]

def test_dataset_validator_accepts_distinct_group_annotations():
    assert validate_records(make_records()) == []

def test_dataset_validator_rejects_possible_identifiers():
    records = make_records()
    records[0]["text"] += " Contact: person@example.com"
    assert any("email-like" in error for error in validate_records(records))

def test_dataset_validator_rejects_duplicate_document_ids():
    records = make_records()
    records[1]["document_id"] = records[0]["document_id"]
    assert any("duplicate document_id" in error for error in validate_records(records))

def test_group_aware_training_pipeline_writes_model_and_report(tmp_path):
    model_path = tmp_path / "model.joblib"
    report_path = tmp_path / "metrics.json"
    report = train_model(make_records(), model_path, report_path)
    assert model_path.exists()
    assert report_path.exists()
    assert report["group_overlap_count"] == 0
    assert report["train_document_count"] > 0
    assert report["test_document_count"] > 0
    assert "clinical safety" in report["warning"]

def test_training_refuses_dataset_with_insufficient_groups(tmp_path):
    records = make_records()
    records = [r for r in records if r["label"] != "prescription" or r["group_id"] == "prescription-group-0"]
    with pytest.raises(ValueError, match="Dataset validation failed"):
        train_model(records, tmp_path / "not-created.joblib")


def test_dataset_validator_handles_unhashable_label_without_crashing():
    records = make_records()
    records[0]["label"] = ["laboratory_report"]
    errors = validate_records(records)
    assert any("unsupported label" in error for error in errors)
