import streamlit as st
from medluna.document_parser import extract_document_text
from medluna.classifier import classify_document
from medluna.extractor import extract_fields
from medluna.validator import review_fields
from medluna.summarizer import summarize_text

st.set_page_config(page_title="MEDLUNA AI", page_icon="🩺", layout="wide")
st.title("🩺 MEDLUNA AI")
st.caption("AI-powered medical document intelligence · Educational prototype")

st.warning("Research/education only. Not for diagnosis, treatment, triage, or clinical decisions. Use synthetic or de-identified files only.")

uploaded = st.file_uploader("Upload a medical document", type=["pdf", "png", "jpg", "jpeg"])
if uploaded:
    with st.spinner("Reading document..."):
        result = extract_document_text(uploaded.getvalue(), uploaded.name)
    if not result.text.strip():
        st.error("No readable text was found. For scanned files, check that Tesseract OCR is installed.")
        if result.warnings:
            for warning in result.warnings:
                st.caption(warning)
        st.stop()

    doc_type, confidence = classify_document(result.text)
    fields = extract_fields(result.text)
    flags = review_fields(fields)
    summary = summarize_text(result.text)

    a, b, c = st.columns(3)
    a.metric("Document category", doc_type.replace("_", " ").title())
    b.metric("Classifier confidence", f"{confidence:.0%}")
    c.metric("Extracted fields", str(sum(v is not None for v in fields.values())))

    st.subheader("AI-generated document overview")
    st.write(summary or "No summary could be generated from the extracted text.")
    st.caption("This is an extractive overview of document text, not a clinical interpretation.")

    st.subheader("Structured information")
    rows = [{"Field": key.replace("_", " ").title(), "Extracted value": str(value) if value is not None else "Not found"} for key, value in fields.items()]
    st.dataframe(rows, use_container_width=True, hide_index=True)

    st.subheader("Review flags")
    if flags:
        for flag in flags:
            st.warning(flag)
    else:
        st.success("No basic format/range flags were triggered. This does not establish that the values are medically normal or correct.")

    with st.expander("View extracted source text"):
        st.text(result.text)
    if result.warnings:
        with st.expander("Extraction notes"):
            for warning in result.warnings:
                st.write(f"- {warning}")
else:
    st.info("Upload a PDF or image to begin. The prototype will extract text, classify the document, identify selected fields, and show review flags.")
    st.markdown("**Starter document types:** lab reports · prescriptions · discharge summaries · clinical notes · referral letters")
