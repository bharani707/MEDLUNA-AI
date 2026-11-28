from medluna.extractor import extract_fields, extract_sections
from medluna.classifier import classify_document
from medluna.validator import review_fields
from medluna.summarizer import summarize_text


def test_extracts_lab_observations_with_evidence():
    text = "Patient ID: ABC123\nAge: 42 years\nHemoglobin: 13.4 g/dL\nGlucose: 98 mg/dL\nHbA1c: 5.6%"
    fields = extract_fields(text)
    assert fields["patient_identifier_detected"] is True
    assert fields["age_years"] == "42"
    values = {item["field"]: item["value"] for item in fields["lab_observations"]}
    assert values["hemoglobin"] == "13.4"
    assert values["fasting_glucose"] == "98"
    assert values["hba1c"] == "5.6"
    assert all(item["source"] for item in fields["lab_observations"])


def test_lab_value_on_following_line_keeps_both_evidence_lines():
    fields = extract_fields("HbA1c\n6.2 %")
    item = next(x for x in fields["lab_observations"] if x["field"] == "hba1c")
    assert item["value"] == "6.2"
    assert item["source"] == "HbA1c | 6.2 %"
    assert item["line"] == 1
    assert item["value_line"] == 2


def test_structured_medication_extraction_preserves_visible_attributes():
    fields = extract_fields("Tab. Metformin 500 mg - 1 tablet twice daily after food for 30 days")
    assert fields["medication_mentions"] == ["metformin"]
    medication = fields["medication_extractions"][0]
    assert medication["strength"] == "500 mg"
    assert medication["dose"] == "1 tablet"
    assert medication["frequency"] == "twice daily"
    assert medication["duration"] == "30 days"
    assert medication["source"].startswith("Tab. Metformin")


def test_medication_extraction_does_not_invent_missing_attributes():
    medication = extract_fields("Amoxicillin prescribed")["medication_extractions"][0]
    assert medication["name"] == "amoxicillin"
    assert medication["strength"] is None
    assert medication["dose"] is None
    assert medication["frequency"] is None
    assert medication["duration"] is None


def test_classifier_routes_laboratory_report():
    label, score = classify_document("Laboratory report glucose test result reference range specimen")
    assert label == "laboratory_report"
    assert 0 < score <= 1


def test_unknown_text_is_not_forced_into_category():
    label, score = classify_document("A completely unrelated paragraph about weather.")
    assert label == "unclassified"
    assert score == 0


def test_negative_lab_value_is_flagged():
    flags = review_fields({"lab_observations": [{"field": "glucose", "value": "-2", "source": "Glucose -2"}]})
    assert any("negative" in flag.lower() for flag in flags)


def test_section_detection():
    sections = extract_sections("Diagnosis:\nAcute condition noted.\nTreatment:\nMedication reviewed.")
    assert "diagnosis" in sections
    assert "treatment" in sections


def test_summary_returns_source_content():
    source = "The patient attended for a follow up visit. Hemoglobin result was recorded in the laboratory report."
    summary = summarize_text(source)
    assert "Hemoglobin result" in summary


def test_pdf_table_extractor_handles_empty_pdf():
    import fitz
    from medluna.document_parser import extract_pdf_tables
    document = fitz.open()
    document.new_page()
    data = document.tobytes()
    document.close()
    tables, warnings = extract_pdf_tables(data)
    assert isinstance(tables, list)
    assert isinstance(warnings, list)



def test_lab_evidence_line_numbers_preserve_blank_lines():
    fields = extract_fields("Header\n\nHbA1c\n\n6.2 %")
    item = next(x for x in fields["lab_observations"] if x["field"] == "hba1c")
    assert item["line"] == 3
    assert item["value_line"] == 5
