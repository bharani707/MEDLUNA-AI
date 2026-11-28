import fitz
import pytest
from medluna.pipeline import process_document, evidence_answer

def test_approval_required():
    with pytest.raises(ValueError):
        process_document(b"", "test.pdf")

def test_pipeline():
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((72,72), "Synthetic laboratory report")
        page.insert_text((72,90), "Hemoglobin 12 g/dL")
        data = doc.tobytes()
    result = process_document(data, "synthetic.pdf", approved=True)
    assert result["status"] == "needs_human_review"
    assert result["fields"]["lab_observations"][0]["value"] == "12"

def test_abstention():
    assert evidence_answer("Hemoglobin 12", "unrelated")["status"] == "insufficient_evidence"
