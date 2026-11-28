"""Review-only visual evidence helpers."""
import pymupdf
from medluna.security import redact

def evidence_rows(fields):
    rows=list(fields.get("field_evidence",{}).values())
    rows+=fields.get("lab_observations",[])+fields.get("medication_extractions",[])
    return [r for r in rows if isinstance(r,dict) and r.get("source") and r.get("page_number")]

def highlight_source(page, source):
    """Only highlight a unique literal match; never infer OCR coordinates."""
    if not source or "[" in source or "|" in source or len(source)>320:
        return False
    hits=page.search_for(source)
    if len(hits)!=1:
        return False
    page.add_highlight_annot(hits[0])
    return True

def review_table_rows(rows, privacy=True):
    result=[]
    for row in rows:
        cells=[str(cell or "") for cell in row]
        if privacy:
            # If contextual redaction changes a row, withhold all its cells.
            joined=" | ".join(cells)
            if redact(joined)!=joined:
                cells=["[Row withheld]"]*len(cells)
            else:
                cells=[redact(cell) for cell in cells]
        result.append(cells)
    return result
