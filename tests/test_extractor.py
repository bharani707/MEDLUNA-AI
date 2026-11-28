from medluna.extractor import extract_fields
from medluna.classifier import classify_document
from medluna.validator import review_fields

def test_extracts_basic_lab_fields():
    text = "Patient ID: ABC123\nAge: 42 years\nHemoglobin: 13.4 g/dL\nGlucose: 98 mg/dL\nHbA1c: 5.6%"
    fields = extract_fields(text)
    assert fields["patient_id"] == "ABC123"
    assert fields["age_years"] == "42"
    assert fields["hemoglobin"] == "13.4"
    assert fields["glucose"] == "98"
    assert fields["hba1c"] == "5.6"

def test_classifier_returns_known_category():
    label, confidence = classify_document("Laboratory report glucose test result reference range")
    assert label in {"laboratory_report", "prescription", "discharge_summary", "clinical_note", "referral_letter"}
    assert 0 <= confidence <= 1

def test_negative_numeric_value_is_flagged():
    flags = review_fields({"glucose": "-2"})
    assert any("negative" in flag.lower() for flag in flags)
