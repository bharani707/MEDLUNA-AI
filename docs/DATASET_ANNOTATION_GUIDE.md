# MEDLUNA AI — Dataset annotation and training guide

## Privacy rule

Do not upload identifiable patient records to this public repository, a public demo, or a shared workspace. Keep any approved corpus on an institutionally controlled, access-restricted system. The repository ignores local annotated/raw data and model artifacts, but .gitignore is not a security boundary.

Use only synthetic data or records for which the required consent, institutional approval, data-use permission, and de-identification review have been completed. Automated pattern checks cannot guarantee anonymity.

## Annotation unit and schema

One JSON object per line (JSONL), with these required fields:

- document_id: random non-identifying document key (e.g. doc-0001).
- group_id: stable pseudonymous patient/source-group key used only to prevent related documents crossing the train/test boundary. Never put a name, MRN, phone number, or other direct identifier here.
- text: extracted text, after the approved de-identification process.
- label: one of laboratory_report, prescription, discharge_summary, clinical_note, referral_letter, or unclassified.

Example (synthetic only):

    {"document_id":"synthetic-001","group_id":"synthetic-group-a","text":"LABORATORY REPORT. Hemoglobin and glucose test results are listed.","label":"laboratory_report"}

The full JSON Schema is in data/annotation_schema.json. The validator flags email-like strings, Indian phone-like strings, and 12-digit identifier-like strings. It cannot detect all names, addresses, dates, IDs, or indirect identifiers; human privacy review remains mandatory.

## Labeling rules

1. Assign one primary category based on the document's main purpose, not every topic mentioned.
2. Use unclassified when the document does not fit supported categories or the text is insufficient.
3. A laboratory report primarily presents test names, measurements, units, and/or reference intervals.
4. A discharge summary describes an inpatient/episode course and discharge plan.
5. A clinical note records an encounter, history, examination, assessment, or plan.
6. A referral letter requests review or care by another clinician/service.
7. A prescription is a medication order/list when prescribing is the primary purpose of the document.
8. If annotators disagree, preserve disagreement for adjudication; do not silently guess.

## Recommended annotation quality process

- Prepare a written handbook with positive, negative, and borderline examples.
- Have two annotators independently label an initial calibration batch.
- Adjudicate disagreements and update the handbook before scaling.
- Record annotator agreement and document exclusions.
- Maintain an immutable test set that is not used for tuning.
- Split by group_id, not random document rows, to prevent related records leaking across partitions.
- Keep data lineage, permissions, access logs, and retention/deletion controls outside this public code repository.

## Validate and train locally

From the repository root, using a restricted local environment and the approved dataset:

    python scripts/validate_dataset.py data/annotated/documents.jsonl
    python scripts/train_classifier.py data/annotated/documents.jsonl

The training script uses TF-IDF features and logistic regression as a transparent first learned baseline. It requires multiple distinct groups per class and searches for a group-aware holdout where every present class appears in both partitions. If the corpus cannot support that split, training stops instead of silently using a leaking or misleading split.

The script writes a local model artifact and metrics report under ignored models/ and reports/ paths. Do not commit them unless there is a deliberate, approved reason and they contain no sensitive information.

## Metrics and limitations

The holdout report includes accuracy, per-class precision/recall/F1, and a confusion matrix. It is not a clinical performance claim. A small convenience sample may produce unstable estimates. Before any external claim, use a sufficiently large, representative, independently annotated, patient-group-separated and locked test corpus; report confidence intervals, class support, annotator agreement, OCR failures, and error analysis.

This model only classifies document type. It does not diagnose disease, interpret results, recommend medicines, or make treatment decisions.
