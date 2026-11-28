# MEDLUNA AI — Technical Plan and Methodology

## 1. Project objective
MEDLUNA AI demonstrates medical-document intelligence: converting PDF and scanned-image content into structured, traceable information that a human reviewer can inspect. It is an academic prototype, not a clinical product.

## 2. Processing architecture
1. **Input validation:** accept PDF, PNG, JPG, JPEG; enforce a configurable upload-size limit.
2. **Document parsing:** use PyMuPDF for embedded PDF text. Pages without text are rendered and passed to Tesseract OCR when installed. Image files use the same OCR path.
3. **Document routing:** transparent keyword scoring proposes one of five document categories. The score is a heuristic match score, not a calibrated probability.
4. **Entity and field extraction:** conservative patterns identify selected laboratory observations, age, document date, blood pressure, medication mentions, and patient-identifier presence. Lab observations retain source snippets, global line numbers, page-local coordinates when parser page markers are present, evidence type (same line or next non-empty line), and a human-review status. General extracted fields (age, date, blood pressure, and identifier presence) also retain source evidence. Medication rows retain page coordinates and a human-review status. The parser avoids consuming an immediately following laboratory label as the previous field's numeric value. A small fixed medication vocabulary extracts visible strength, dose, frequency, route, and duration when present on the same line; absent attributes remain null.
5. **Section extraction:** identify common headings such as history, diagnosis, investigations, treatment, and follow-up.
6. **Quality checks:** flag parse failures and basic formatting issues. No disease classification or clinical reference-range interpretation is performed.
7. **Overview:** select relevant source sentences; no generative clinical interpretation is produced.
8. **Review and export:** display source text, extracted fields, medication details, PDF tables where supported, section content, diagnostics, and a JSON export.

## 3. Current extraction scope
Initial lab vocabulary: hemoglobin, glucose, HbA1c, total/HDL/LDL cholesterol, triglycerides, creatinine, urea, platelet count, WBC count, and RBC count. Medication detection uses a small fixed vocabulary and will miss many drugs. OCR and layout variations can produce false or missed matches. Units are captured when recognizable; otherwise a default label may be displayed and must be checked against the source.

## 4. Evaluation plan
Create an appropriately licensed, consented or properly de-identified corpus. Annotate document categories, fields, units, and evidence spans. Split at patient/document level before any model fitting. Report per-class precision/recall/F1, macro-F1, field-level precision/recall, evidence-span accuracy, OCR character/word error rates, and failure rates. Keep a locked test set and publish the annotation guide. The current keyword router has no benchmarked accuracy; do not report its heuristic score as model confidence.

## 5. Experimental supervised classifier pipeline
A separate optional training script uses TF-IDF word/bi-gram features and logistic regression for document-type classification. It validates a local JSONL annotation file and uses GroupShuffleSplit with a stable pseudonymous group key to avoid group leakage between training and holdout partitions. It refuses insufficient class/group coverage. No trained artifact is committed because the repository contains only synthetic software-test examples, not a representative approved corpus. The dashboard can load a trusted local artifact when explicitly configured and falls back to keyword routing if loading fails. Joblib artifacts are executable serialization and must never be loaded from untrusted sources. See docs/DATASET_ANNOTATION_GUIDE.md and docs/SYNTHETIC_DATA_AND_DATASET_SOURCES.md.

## 6. Roadmap
- [x] Replace ECG code and metadata with MEDLUNA identity
- [x] PDF/image ingestion with OCR fallback
- [x] Evidence-linked laboratory extraction baseline
- [x] Document routing and section detection
- [x] Human-review dashboard and JSON export
- [x] Basic data-quality flags and tests
- [x] Structured medication extraction and regression tests
- [x] Best-effort digital PDF table extraction (scanned-table reconstruction remains open)
- [x] Limited evidence-linked medication attribute extraction baseline
- [x] Page-aware evidence coordinates and source traces for supported fields
- [x] Explicit human-review status attached to extracted evidence
- [ ] Broader medication NER with a validated vocabulary and annotated evaluation
- [x] Annotation schema, local dataset validator, and group-aware ML training pipeline
- [ ] Approved annotated evaluation dataset and reproducible benchmark
- [ ] Optional transformer-based document understanding
- [ ] Authentication, encryption, access control, audit trails, retention/deletion controls before real-data deployment

## 7. Privacy, security, and clinical boundary
No real patient data is included. Do not upload identifiable health information to public demos or commit it to Git. A production healthcare system would require threat modelling, secure storage, encryption, access control, audit logs, retention/deletion policies, institutional review, legal/regulatory assessment, and clinical validation. Extracted content may be incorrect or incomplete and must not be used for diagnosis, treatment, triage, emergency routing, or other patient-care decisions.
