from medluna.retrieval import retrieve_evidence

def test_retrieval():
    rows = retrieve_evidence("[Page 1]\nSynthetic report\n[Page 2]\nHemoglobin 12 g/dL", "hemoglobin")
    assert rows[0]["page_number"] == 2
    assert rows[0]["review_required"]

def test_no_match():
    assert retrieve_evidence("Hemoglobin 12", "unrelated") == []
    assert retrieve_evidence("", "hemoglobin") == []
