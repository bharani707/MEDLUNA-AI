import fitz
from medluna.document_parser import extract_document_text

def test_digital_layout():
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "Synthetic laboratory report")
        data = doc.tobytes()
    result = extract_document_text(data, "synthetic.pdf")
    assert result.pages[0].blocks
    assert len(result.pages[0].blocks[0]["bbox"]) == 4
    assert "Synthetic" in result.pages[0].blocks[0]["text"]
