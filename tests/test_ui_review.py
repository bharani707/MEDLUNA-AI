import pymupdf
from medluna.ui_review import highlight_source, review_table_rows

def test_highlight_unique_and_ambiguous():
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((72,72),"Hemoglobin: 12 g/dL")
        assert highlight_source(page,"Hemoglobin: 12 g/dL")
        assert len(list(page.annots()))==1
        page.insert_text((72,100),"Hemoglobin: 12 g/dL")
        assert not highlight_source(page,"Hemoglobin: 12 g/dL")
        assert not highlight_source(page,"[Identifier redacted]")

def test_table_cells():
    assert review_table_rows([["Hemoglobin","12","g/dL"]])==[["Hemoglobin","12","g/dL"]]
    assert review_table_rows([["Email","test@example.com"]])==[["[Row withheld]","[Row withheld]"]]
