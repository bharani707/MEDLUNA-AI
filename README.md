# MEDLUNA-AI
Medical document intelligence with evidence-linked extraction — academic AI/ML prototype.

**Safety:** Synthetic or approved de-identified documents only. Not for diagnosis, treatment, triage or patient care. No clinical validation or production certification.

## Capabilities
PDF/image parsing, Tesseract OCR, keyword and optional trusted local TF-IDF classification, selected laboratory and medication extraction, source evidence, quality flags, digital PDF tables, nonclinical comparison, experimental local transformer NER and retrieval/generation, bounded agent orchestration, illustrative FHIR and claim checks, FastAPI metadata service, SQLite/PostgreSQL, JWT or local shared-key authentication, Streamlit review workspace and JSON export. Models are optional; default API uses baseline extraction and lexical retrieval.

## Architecture
```mermaid
flowchart TD
 U[Approved synthetic PDF or image] --> S[Streamlit review workspace]
 S --> A[FastAPI authentication and intake]
 A --> P[PyMuPDF / Tesseract]
 P --> R[Heuristic redaction]
 R --> O[Bounded orchestration]
 O --> C[Classification and extraction]
 O --> Q[Lexical or optional local semantic retrieval]
 C --> V[Evidence and quality review]
 Q --> V
 V --> S
 A --> D[(SQLite or PostgreSQL metadata)]
 S --> J[Human review and JSON export]
```

## Local quick start
Use Python 3.11 (CI browser environment), install Tesseract separately for OCR, then:
```bash
git clone https://github.com/bharani707/MEDLUNA-AI.git
cd MEDLUNA-AI
python -m venv .venv
```
Activate with `source .venv/bin/activate` on Linux/macOS or `.venv\Scripts\Activate.ps1` in PowerShell. Install `pip install -r requirements.txt`. In two activated terminals set the same independently generated local MEDLUNA_API_KEY environment variable (PowerShell: $env:MEDLUNA_API_KEY; POSIX: export MEDLUNA_API_KEY). Do not commit it.
```bash
# terminal 1
python -m uvicorn medluna.api:app --host 127.0.0.1 --port 8000
# terminal 2
streamlit run app.py --server.address 127.0.0.1
```
Open http://127.0.0.1:8501. Shared-key mode is for a trusted local operator only. For JWT and PostgreSQL configuration see the backend and security guides. For container deployment use the Ubuntu minimal Compose configuration, not the legacy Debian image.

## Verified academic results
At abf2e915664d8657eaef094f95fb368b0a6a8b30: [109 regression tests passed](https://github.com/bharani707/MEDLUNA-AI/actions/runs/46164500727) in 3.46 seconds (one warning), [both Chromium authentication modes passed](https://github.com/bharani707/MEDLUNA-AI/actions/runs/46164500795), [security audit passed](https://github.com/bharani707/MEDLUNA-AI/actions/runs/46164500738). Earlier synthetic evaluation: TF-IDF 10/12 correct; frozen BioBERT and ClinicalBERT 11/12 each; LayoutLMv3 9/12 (text/neutral boxes only); laboratory extraction 22 TP, zero FP/FN on 19 authored PDFs; RAG retrieval/abstention 5/6 and exact answer/abstention 4/6. These are small synthetic experiments, not clinical accuracy or production throughput.

## Documentation
- [Evaluation](docs/EVALUATION.md)
- [Deployment](docs/DEPLOYMENT.md)
- [UI acceptance](docs/UI_UX.md)
- [Backend](docs/BACKEND_API.md)
- [Security and privacy](docs/SECURITY_PRIVACY.md)
- [Transformer experiments](docs/TRANSFORMER_EXPERIMENTS.md)
- [Agents](docs/AGENTS.md)
- [Interoperability and claims](docs/INTEROPERABILITY_RCM.md)
- [Dataset policy](docs/SYNTHETIC_DATA_AND_DATASET_SOURCES.md)

Run `pytest -q` for regression tests. Historical stage documents contain chronological checkpoints; later closure sections supersede earlier pending statuses.

## Limitations
Heuristic redaction is not guaranteed de-identification. No real patient corpus, full scanned-table reconstruction, comprehensive WCAG certification, server-side JWT revocation, clinical validation, public deployment or production security certification. Model scores are uncalibrated. Load only trusted artifacts; model licenses and provenance require review. No open-source project license selected; standard copyright applies.

Stages 1–14 accepted at academic prototype scope. Stage 15 documentation and handover in progress.
