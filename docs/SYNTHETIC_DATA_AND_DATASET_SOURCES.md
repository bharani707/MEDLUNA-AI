# Synthetic data and external dataset policy

## What this repository generates

Run:

\`\`\`bash
python scripts/generate_synthetic_corpus.py
python scripts/validate_dataset.py data/generated/synthetic_documents.jsonl
python scripts/train_classifier.py data/generated/synthetic_documents.jsonl
\`\`\`

The generator creates fictional document text for six routing labels: laboratory report, prescription, discharge summary, clinical note, referral letter, and unclassified. It varies wording and layout families, uses deterministic seeds, and assigns a group identifier to each template family so the evaluation split can hold out entire layout families.

Generated files are written beneath \`data/generated/\`, which is ignored by Git. The generator source is committed; generated corpora, model artifacts, and reports are not.

**Interpretation:** this corpus tests code paths, reproducibility, class routing, and group-aware split mechanics. It does not represent real hospitals, clinicians, patients, languages, handwriting, OCR noise, population diversity, or clinical documentation. Accuracy on it is not evidence of clinical accuracy or generalization.

## Potential external sources

### Synthea

[Synthea](https://github.com/synthetichealth/synthea) is an open-source synthetic patient generator. Its official project describes its records as synthetic, not real, and supports FHIR, C-CDA, and CSV exports. It is useful for testing structured healthcare-data interoperability and generating synthetic clinical histories. It does not automatically provide a corpus of scanned hospital PDFs or the six document-type labels required by this project; an additional document-rendering and annotation layer would be needed.

The Synthea source repository is published under Apache-2.0. Review the exact license and documentation for the version used before redistributing generated outputs. See the [official Synthea repository](https://github.com/synthetichealth/synthea) and [Synthea project site](https://synthetichealth.github.io/synthea/).

### PhysioNet / MIMIC

MIMIC datasets are valuable research resources but are not open-download data. Access requires PhysioNet credentialing, completion of the required human-subjects research training, and signing the applicable dataset-specific Data Use Agreement. Student applicants are asked to provide a supervisor reference. Access is not transferable between team members.

- [MIMIC access instructions](https://mimic.mit.edu/docs/faq/how-to-get-access.html)
- [MIMIC getting started](https://mimic.mit.edu/docs/gettingstarted/)
- [PhysioNet data access FAQ](https://physionet.org/about/faqs/)

The PhysioNet agreement imposes restrictions on sharing and third-party services. Its guidance specifically warns against sending credentialed data to online LLM services unless all requirements, including zero data retention, are met. Do not upload restricted MIMIC data to this public repository, public issue trackers, public demos, or unapproved third-party APIs.

### Dataset selection checklist

Before using any external dataset, record and verify:

1. Exact dataset version and source URL.
2. License and access tier (open, restricted, credentialed, or contributor-review).
3. Whether academic use, model training, derived artifacts, and redistribution are permitted.
4. Required credentialing, training, institutional approval, and Data Use Agreement.
5. Whether the dataset actually contains document images/PDFs or only structured tables/notes.
6. Whether document-level labels and patient/source grouping are available.
7. Whether derived models, metrics, examples, or screenshots may be shared.
8. Whether any data can be processed by external services; default to local processing for restricted records.

No external clinical dataset is bundled or downloaded by this project. Do not interpret de-identification as a guarantee against re-identification. Use only data for which the project team has documented authorization.

## Evaluation plan when an approved corpus becomes available

- Freeze an untouched test set before iterative development.
- Split by patient or source-document family, never by random page/snippet when related pages could leak across partitions.
- Keep annotation guidelines and adjudication decisions versioned.
- Measure per-class precision, recall, F1, macro-F1, confusion matrix, and abstention/unknown handling.
- Separately measure OCR character/word error, field extraction precision/recall, evidence-span correctness, and table extraction quality.
- Report dataset size, class balance, source mix, language, scan quality, missingness, and confidence intervals where appropriate.
- Include failure analysis and human-review requirements.
- Do not present synthetic benchmark results as clinical validation, patient benefit, or evidence of safe use.
