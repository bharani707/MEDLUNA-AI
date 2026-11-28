# MEDLUNA AI
## AI-Powered Medical Document Intelligence and Clinical Information Extraction

MEDLUNA AI is an educational document-intelligence prototype that turns medical PDFs and scanned images into structured, reviewable information. It demonstrates document text extraction, document-type classification, clinical-field extraction, basic consistency checks, and concise summaries.

> **Safety and scope:** MEDLUNA AI is not a medical device, diagnostic system, clinical decision-support system, or substitute for a qualified healthcare professional. Extracted values and summaries may be incomplete or incorrect. Do not use this prototype for diagnosis, treatment, triage, insurance adjudication, or emergency decisions. Use synthetic or properly de-identified documents only.

## What it does

1. Accepts PDF, PNG, and JPEG medical documents.
2. Extracts embedded PDF text and attempts OCR for scanned pages/images.
3. Classifies a document into a small set of categories using a TF-IDF + Logistic Regression baseline.
4. Extracts selected fields such as dates, age, common laboratory values, blood pressure, and medication mentions.
5. Runs transparent format/range heuristics and flags values for human review. These are not clinical interpretations.
6. Produces a short extractive summary from the document text.
7. Displays the original extracted text alongside the structured output so users can verify every result.

Supported starter categories: laboratory report, prescription, discharge summary, clinical note, and referral letter.

## Architecture

```text
PDF / scanned image
        |
        v
Text extraction (PyMuPDF / optional Tesseract OCR)
        |
        v
Text cleanup
        |
        +----------------------------+
        |                            |
        v                            v
TF-IDF document classifier     Field extraction
        |                            |
        +-------------+--------------+
                      |
                      v
             Heuristic validation
                      |
                      v
             Extractive summary
                      |
                      v
             Streamlit review UI
```

## Quick start

Python 3.10 or 3.11 is recommended.

```bash
git clone https://github.com/bharani707/MEDLUNA-AI.git
cd MEDLUNA-AI
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux:
```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

### OCR setup (optional)

Text-based PDFs work without OCR. For scanned PDFs and images, install the Tesseract OCR engine separately and ensure its executable is available on your PATH. Then install the Python packages from requirements.txt; MEDLUNA AI will attempt OCR and show a warning if the engine is unavailable.

## Extracted information

The first implementation extracts a limited set of fields using transparent patterns:
- document date, patient age, and patient identifier when explicitly present;
- hemoglobin, glucose, HbA1c, total cholesterol, and blood pressure when recognizable;
- medication-name mentions from a small starter vocabulary.

This is not comprehensive clinical NLP. OCR errors, unusual layouts, handwritten content, units, and ambiguous values can cause missed or incorrect extraction. Always compare extracted values with the source document.

## Project structure

```text
app.py
medluna/
  classifier.py
  document_parser.py
  extractor.py
  summarizer.py
  validator.py
tests/
  test_extractor.py
docs/
  METHODOLOGY.md
requirements.txt
```

## Evaluation plan

The bundled classifier uses a small, hand-authored synthetic training corpus only to demonstrate the pipeline. It is not a benchmark and must not be presented as evidence of real-world accuracy. Before making performance claims, create a consented/de-identified and appropriately licensed evaluation set, define document-level train/test splits, manually annotate ground truth, and report per-class precision, recall, F1, extraction precision/recall, and OCR failure rates. Do not split pages from the same document across train and test.

## Limitations and responsible use

- No real patient records are bundled with this repository.
- Do not upload identifiable patient data to a public demo or public repository.
- Do not treat heuristic flags or summaries as medical advice.
- The starter medication vocabulary and field patterns are incomplete.
- Handwriting recognition is not supported as a reliable capability.
- No clinical validation, regulatory clearance, security audit, or production deployment is claimed.

## Development status

- [x] Initial Streamlit workflow and document upload
- [x] PDF text extraction and optional OCR fallback
- [x] Baseline document classification
- [x] Starter clinical-field extraction
- [x] Transparent heuristic review flags
- [x] Extractive summary
- [ ] Build and annotate a de-identified evaluation dataset
- [ ] Measure classification and extraction performance
- [ ] Add robust layout-aware extraction and multilingual OCR
- [ ] Add authentication, access control, encryption, audit logs, and secure storage before any real-world deployment

## License

No license has been selected yet. Standard copyright applies until a license is added.
