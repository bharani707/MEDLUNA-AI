from medluna.document_quality import assess_page, compare_labs

def test_sparse_and_invalid():
    assert set(assess_page("abc\ufffd", "ocr")["flags"]) == {"sparse_text", "invalid_characters"}

def test_failed_page():
    assert "extraction_failed" in assess_page("", "failed")["flags"]

def test_comparison():
    a = {"lab_observations": [{"field": "hb", "value": "12", "unit": "g/dL"}]}
    b = {"lab_observations": [{"field": "hb", "value": "13", "unit": "g/dL"}]}
    assert compare_labs(a, b)[0]["status"] == "reported_value_changed"
    b["lab_observations"][0]["unit_inferred"] = True
    assert compare_labs(a, b)[0]["status"] == "units_require_review"
    assert compare_labs(a, {})[0]["status"] == "missing"
