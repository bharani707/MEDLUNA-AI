# MEDLUNA AI
### Medical Document Intelligence with Evidence-Linked Information Extraction

MEDLUNA AI is an academic AI/ML prototype that converts medical PDFs and scanned images into structured, reviewable information. It combines document parsing, OCR fallback, explainable document routing, selected clinical-field extraction, section detection, quality checks, and a human-review dashboard.

> **Safety:** This is an educational prototype, not a medical device or clinical decision-support system. It must not be used for diagnosis, treatment, triage, emergency routing, or patient-care decisions. Use synthetic or properly de-identified documents only.

## Current capabilities

- Upload PDF, PNG, JPG, and JPEG documents.
- Extract embedded PDF text with PyMuPDF.
- Attempt OCR on scanned PDF pages and images with Tesseract.
- Route documents into laboratory report, prescription, discharge summary, clinical note, or referral letter using transparent keyword scoring.
- Extract selected laboratory observations (hemoglobin, glucose, HbA1c, lipid values, creatinine, urea, blood counts) with source-line evidence, including adjacent-line value layouts.
- Extract a limited set of medication mentions and visible attributes (strength, dose, frequency, route, duration) with the original source line.
- Detect selected metadata, medication mentions, blood pressure, and common document sections.
- Display extraction diagnostics and basic data-quality flags.
- Download structured extraction output as JSON.
- Validate a locally stored, approved annotation corpus before model fitting.
- Generate deterministic synthetic document text across all six routing labels, with layout-family groups for holdout testing.
- Train an experimental TF-IDF + logistic-regression document classifier with group-aware holdout evaluation.

The document-type score is a heuristic match score, not a calibrated probability or accuracy estimate. The medication vocabulary and extraction patterns are intentionally limited.

## Architecture

```text
PDF / image
    |
    v
Input validation
    |
    v
PyMuPDF text extraction / Tesseract OCR
    |
    v
Normalized page text
    |
    +---------------------+----------------------+
    |                     |                      |
    v                     v                      v
Document routing    Field extraction       Section detection
    |                     |                      |
    +---------------------+----------------------+
                          |
                          v
                 Data-quality review
                          |
                          v
              Evidence-linked dashboard
                          |
                          v
                    JSON export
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

Open the local Streamlit URL, normally http://localhost:8501.

### OCR installation

Text-based PDFs do not require OCR. For scanned PDFs and images, install the Tesseract OCR engine separately and ensure it is available on PATH. The Python package `pytesseract` is only a wrapper; it does not install the OCR engine.

## Repository structure

```text
app.py
medluna/
  classifier.py
  document_parser.py
  extractor.py
  summarizer.py
  validator.py
scripts/
  generate_synthetic_corpus.py
  evaluate_baseline.py
  validate_dataset.py
  train_classifier.py
data/
  annotation_schema.json
docs/
  METHODOLOGY.md
  DATASET_ANNOTATION_GUIDE.md
evaluation/
  synthetic_cases.json
tests/
  test_extractor.py
  test_dataset_pipeline.py
requirements.txt
```

## Run tests and baseline evaluation

```bash
pytest -q
python scripts/evaluate_baseline.py evaluation/synthetic_cases.json
python scripts/generate_synthetic_corpus.py
python scripts/validate_dataset.py data/generated/synthetic_documents.jsonl
python scripts/train_classifier.py data/generated/synthetic_documents.jsonl
# For an approved, locally stored annotation corpus, use its JSONL path instead.
```

The included evaluation cases and generated corpus are synthetic software tests only. They are not clinical evidence and cannot establish real-world accuracy. See [evaluation/README.md](evaluation/README.md), [docs/DATASET_ANNOTATION_GUIDE.md](docs/DATASET_ANNOTATION_GUIDE.md), and [docs/SYNTHETIC_DATA_AND_DATASET_SOURCES.md](docs/SYNTHETIC_DATA_AND_DATASET_SOURCES.md) for dataset sourcing, privacy requirements, and evaluation policy. No approved real-world dataset is included.

GitHub Actions runs the test suite on pushes and pull requests to `main`.

## Known limitations

- No real patient dataset is included; the ML training pipeline is provided but cannot be meaningfully trained until an approved annotated corpus is supplied.
- Keyword routing is a transparent baseline, not a trained or validated classifier.
- OCR can fail on poor scans, handwriting, complex tables, and multilingual documents.
- PDF table detection is best-effort for digitally encoded tables; scanned-image table reconstruction is not supported.
- Extraction patterns may miss fields or attach incorrect values; always verify source snippets.
- Medication extraction uses a small fixed vocabulary and line-oriented patterns; it will miss many medicines and complex or multi-line prescriptions. Extracted attributes are not interpreted as instructions.
- Section detection relies on recognizable headings.
- No clinical accuracy, security audit, regulatory clearance, or production readiness is claimed.

## Research evaluation plan

A meaningful evaluation requires an appropriately licensed, consented or de-identified corpus with document-level annotations. Split by patient/document before fitting any learned model. Report per-class precision, recall and F1; field-level extraction precision/recall; evidence-span accuracy; OCR error rates; and failure cases. Do not describe the current heuristic score as model confidence.

## Responsible use and privacy

Do not upload identifiable patient records to public deployments or commit them to GitHub. This prototype does not provide production-grade authentication, encryption, audit trails, access controls, or retention management. Those controls and appropriate legal, institutional, ethical, regulatory, and clinical reviews are prerequisites before any real-world healthcare use.

## License

No open-source license has been selected. Standard copyright applies until a license is added.
