from medluna.extractor import extract_fields

def test_no_cross_page_value():
    result = extract_fields("[Page 1]\nHemoglobin\n[Page 2]\n12.5")
    assert not result["lab_observations"]

def test_inferred_unit_flag():
    assert extract_fields("Hemoglobin 12.5")["lab_observations"][0]["unit_inferred"]
    assert not extract_fields("Hemoglobin 12.5 g/dL")["lab_observations"][0]["unit_inferred"]

def test_identifier_evidence_redacted():
    result = extract_fields("Patient ID: ABC123")
    assert result["patient_identifier_detected"]
    assert "ABC123" not in str(result)
