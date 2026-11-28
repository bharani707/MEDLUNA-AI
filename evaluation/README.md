# Baseline evaluation

Run the reproducible, exact-match baseline evaluator from the repository root:

\`\`\`bash
python scripts/evaluate_baseline.py evaluation/synthetic_cases.json
\`\`\`

The included cases are entirely synthetic and exist to smoke-test the evaluation
pipeline. They are not representative of clinical documents and their scores are
not a benchmark, clinical validation, or a claim of model accuracy.

## Annotation format

Each JSON array item contains:
- \`id\`: unique synthetic/document identifier (do not use patient identifiers).
- \`text\`: OCR/text-extracted content to evaluate.
- \`expected_category\`: one expected routing label.
- \`expected_lab_observations\`: list of \`field\` and exact \`value\` pairs.
- \`expected_medications\`: list of expected normalized names from the current limited vocabulary.

## Before evaluating real-world performance

1. Obtain appropriate institutional, legal, ethics, licensing, and privacy approvals.
2. Use consented or properly de-identified records; never commit raw patient documents.
3. Create an annotation guide and have independent annotators label categories, values,
   units, and evidence spans.
4. Split at patient level before model development; keep a locked test set.
5. Report per-class precision, recall, F1, macro-F1, field-level precision/recall,
   unit accuracy, evidence-span accuracy, OCR error rates, and failure cases.
6. Record dataset composition, exclusions, missingness, confidence intervals, and
   annotator agreement.
7. Do not use this prototype's output for diagnosis, treatment, triage, or patient care.

The current script measures document-category accuracy and exact-match precision,
recall, and F1 for selected lab observations and medication names. It does not assess
clinical correctness, semantic equivalence, unit conversion, or evidence-span quality.
