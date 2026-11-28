# MEDLUNA-AI — Academic project report
## Abstract
Medical documents often contain unstructured text and heterogeneous layouts. MEDLUNA-AI investigates a local, evidence-linked pipeline for converting approved synthetic or de-identified documents into structured research data. It combines PDF parsing, OCR, rule-based extraction, experimental machine learning and local pretrained models, with a review interface and metadata API. Evaluation uses authored synthetic examples; results cannot establish clinical accuracy.
## Problem and objectives
Reduce manual transcription effort in a research prototype, preserve source evidence, expose uncertainty and support reproducible evaluation. Non-goals: diagnosis, treatment, clinical decision support, autonomous claim adjudication and production healthcare deployment.
## Methodology
PyMuPDF extracts digital text; Tesseract handles raster inputs. Page-aware extraction identifies selected lab and medication fields. Keyword routing and TF-IDF/logistic regression provide baselines. Optional local biomedical NER and MiniLM retrieval with FLAN-T5 constrained generation are experimental. A bounded orchestrator routes allowlisted steps; human review remains mandatory. See METHODOLOGY.md, TRANSFORMER_EXPERIMENTS.md and AGENTS.md.
## Architecture
```mermaid
flowchart LR
 I[Approved document] --> A[Authenticated intake]
 A --> P[Parsing / OCR]
 P --> R[Redaction]
 R --> E[Routing and extraction]
 E --> V[Evidence and quality checks]
 V --> H[Human review]
 H --> J[JSON export]
 A --> D[(Metadata database)]
```
## Implementation
Python, PyMuPDF, Tesseract, scikit-learn, optional PyTorch/Transformers, FastAPI, SQLAlchemy, Alembic, SQLite/PostgreSQL, Streamlit, Docker Compose, GitHub Actions, MLflow, DVC, Prometheus, Grafana. The default API does not require pretrained models. Metadata persistence is separate from session-only document results. FHIR-style output and claim checks are illustrative.
## Results
See FINAL_RESULTS.md for denominators and workflow evidence. Final UI acceptance passed both authentication modes, 109 regression tests and dependency/static audit. Synthetic classification and extraction results are limited to their respective authored datasets.
## Security and ethics
Approval gate, size and signature checks, heuristic redaction, local authentication, role restrictions, rate limiting, owner-scoped metadata, optional encrypted audit events and retention. No guaranteed de-identification, comprehensive security certification or token revocation. Do not use identifiable patient records.
## Conclusion and future work
The academic prototype demonstrates evidence-linked document processing and reproducible local integration. Future work: independent approved datasets, multilingual and handwritten OCR, scanned table reconstruction, calibrated models, robust token revocation, accessibility and independent security/clinical evaluation.
## References
Project methodology, evaluation, deployment, backend and security documents in this directory. External technology documentation: https://pymupdf.readthedocs.io/ ; https://tesseract-ocr.github.io/ ; https://scikit-learn.org/ ; https://fastapi.tiangolo.com/ ; https://docs.streamlit.io/ ; https://huggingface.co/docs/transformers/ . These are reference entry points, not a completed literature review.
