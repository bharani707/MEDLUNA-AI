import json
import os
import pandas as pd
import streamlit as st

from medluna.document_parser import extract_document_text, extract_pdf_tables
from medluna.classifier import classify_document_with_metadata
from medluna.extractor import extract_fields, extract_sections
from medluna.validator import review_fields
from medluna.summarizer import summarize_text

st.set_page_config(page_title="MEDLUNA AI", page_icon="🩺", layout="wide")
st.title("MEDLUNA AI")
st.caption("Medical document intelligence · Human-review-first research prototype")
st.warning(
    "Educational prototype only — not a medical device or clinical decision-support system. "
    "Do not use for diagnosis, treatment, triage, or emergency decisions. "
    "Use synthetic or properly de-identified documents only."
)

MAX_MB = int(os.getenv("MAX_UPLOAD_MB", "15"))
uploaded = st.file_uploader("Upload a medical document", type=["pdf", "png", "jpg", "jpeg"], help=f"Maximum file size: {MAX_MB} MB")
st.caption("Supported: text-based PDFs, scanned PDFs (with local Tesseract), PNG and JPEG images.")

if uploaded:
    if uploaded.size > MAX_MB * 1024 * 1024:
        st.error(f"File exceeds the {MAX_MB} MB upload limit.")
        st.stop()
    with st.spinner("Extracting document text..."):
        result = extract_document_text(uploaded.getvalue(), uploaded.name, os.getenv("OCR_LANGUAGE", "eng"))
    if not result.text.strip():
        st.error("No readable text was extracted.")
        for warning in result.warnings:
            st.write(f"- {warning}")
        st.stop()

    pdf_tables, table_warnings = extract_pdf_tables(uploaded.getvalue()) if uploaded.name.lower().endswith('.pdf') else ([], [])
    result.warnings.extend(table_warnings)
    classification = classify_document_with_metadata(result.text)
    category = classification["label"]
    routing_score = classification["score"]
    fields = extract_fields(result.text)
    sections = extract_sections(result.text)
    flags = review_fields(fields)
    summary = summarize_text(result.text)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Pages processed", result.page_count)
    m2.metric("OCR pages", result.ocr_pages)
    m3.metric("Document type", category.replace("_", " ").title())
    m4.metric("Lab values found", len(fields["lab_observations"]))
    st.caption(f"Routing method: {classification['method'].replace('_', ' ')} · score: {routing_score:.0%}. {classification['note']}")

    tab_overview, tab_fields, tab_tables, tab_sections, tab_source = st.tabs(["Overview", "Extracted data", "PDF tables", "Document sections", "Source text"])
    with tab_overview:
        st.subheader("Document overview")
        st.write(summary or "No concise overview could be generated.")
        st.caption("Extractive text selection only; it does not infer diagnoses or generate medical advice.")
        if flags:
            st.subheader("Data-quality review")
            for flag in flags:
                st.warning(flag)
        if result.warnings:
            st.subheader("Extraction diagnostics")
            for warning in result.warnings:
                st.info(warning)

    with tab_fields:
        st.subheader("Laboratory observations")
        observations = fields["lab_observations"]
        if observations:
            st.dataframe(pd.DataFrame(observations), use_container_width=True, hide_index=True)
        else:
            st.info("No supported laboratory values were detected.")
        st.subheader("Medication details (limited vocabulary)")
        medication_rows = fields["medication_extractions"]
        if medication_rows:
            st.dataframe(pd.DataFrame(medication_rows), use_container_width=True, hide_index=True)
        else:
            st.info("No medicines from the prototype's limited vocabulary were detected. This is not proof that the document contains no medication.")
        st.subheader("Other extracted fields")
        other = {k: v for k, v in fields.items() if k not in {"lab_observations", "medication_extractions"}}
        st.json(other)
        evidence_rows = []
        for field_name, item in fields.get("field_evidence", {}).items():
            evidence_rows.append({
                "field": field_name,
                "value": item["value"],
                "source evidence": item["source"],
                "page": item.get("page_number"),
                "page line": item.get("page_line"),
                "global line": item.get("line"),
                "review": item.get("review_status"),
            })
        if evidence_rows:
            st.subheader("Evidence trace for extracted fields")
            st.dataframe(pd.DataFrame(evidence_rows), use_container_width=True, hide_index=True)
        export_payload = {
            "document_name": uploaded.name,
            "document_type": category,
            "document_type_routing_score": routing_score,
            "document_type_routing_method": classification["method"],
            "document_type_routing_note": classification["note"],
            "fields": fields,
            "sections": sections,
            "pdf_tables": pdf_tables,
            "review_flags": flags,
            "safety_note": "Unverified research extraction; not for clinical decisions."
        }
        st.download_button("Download structured JSON", json.dumps(export_payload, indent=2, ensure_ascii=False), file_name="medluna_extraction.json", mime="application/json")

    with tab_tables:
        st.caption("Best-effort digital PDF table detection. Scanned-image table reconstruction is not supported yet.")
        if pdf_tables:
            for item in pdf_tables:
                st.markdown(f"**Page {item['page']} · Table {item['table']}**")
                width = max((len(row) for row in item["rows"]), default=0)
                normalized = [row + [""] * (width - len(row)) for row in item["rows"]]
                st.dataframe(pd.DataFrame(normalized), use_container_width=True, hide_index=True)
        else:
            st.info("No digital PDF tables were detected.")

    with tab_sections:
        if sections:
            for name, content in sections.items():
                with st.expander(name.replace("_", " ").title(), expanded=True):
                    st.write(content)
        else:
            st.info("No supported section headings were detected. View source text to review the document.")

    with tab_source:
        st.text_area("Extracted text (verify against the original document)", result.text, height=420)
        st.caption("Page markers are retained where text was extracted.")
else:
    st.info("Upload a document to start. MEDLUNA AI will extract text, identify a likely document category, find selected fields, and present evidence for human verification.")
    st.markdown("**Initial supported categories:** laboratory report · prescription · discharge summary · clinical note · referral letter")
    st.markdown("**Privacy:** files are processed in the active app session and are not intentionally written to disk by this prototype. Avoid uploading identifiable records to public or shared deployments.")
