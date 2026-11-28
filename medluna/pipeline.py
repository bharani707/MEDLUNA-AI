"""Deterministic orchestration for synthetic or approved de-identified documents."""
from medluna.document_parser import extract_document_text
from medluna.classifier import classify_document_with_metadata
from medluna.extractor import extract_fields
from medluna.validator import review_fields
from medluna.summarizer import summarize_text
from medluna.retrieval import retrieve_evidence
from medluna.transformer_ner import extract_entities

def process_document(data: bytes, filename: str, *, approved: bool = False, ner_model_path: str | None = None) -> dict:
    if not approved:
        raise ValueError("Only synthetic or approved de-identified documents are permitted.")
    if len(data) > 20 * 1024 * 1024:
        raise ValueError("Document exceeds 20 MiB limit.")
    parsed = extract_document_text(data, filename)
    if not parsed.text.strip():
        return {"status": "extraction_failed", "warnings": parsed.warnings}
    fields = extract_fields(parsed.text)
    return {"status": "needs_human_review", "classification": classify_document_with_metadata(parsed.text),
            "fields": fields, "experimental_ner": extract_entities(parsed.text, ner_model_path), "quality": [p.quality for p in parsed.pages],
            "warnings": parsed.warnings, "review_flags": review_fields(fields),
            "summary": summarize_text(parsed.text),
            "notice": "Academic prototype; not for patient care."}

def evidence_answer(text: str, question: str) -> dict:
    evidence = retrieve_evidence(text, question)
    return {"status": "evidence_found" if evidence else "insufficient_evidence",
            "evidence": evidence, "generated_answer": None,
            "review_required": True}

def document_question(data: bytes, filename: str, question: str, *, approved=False,
                      encoder=None, generator=None) -> dict:
    """Process one approved document; never send document content to a remote model."""
    from medluna.rag import answer
    if not approved:
        return {"status":"approval_required","answer":None,"sources":[],"review_required":True}
    if len(data)>20*1024*1024:
        raise ValueError("Document exceeds 20 MiB limit.")
    parsed = extract_document_text(data, filename)
    if not parsed.text.strip():
        return {"status":"extraction_failed","answer":None,"sources":[],"review_required":True}
    if encoder is None:
        return evidence_answer(parsed.text, question)
    return answer(parsed.text, question, approved=True, encoder=encoder, generator=generator)
