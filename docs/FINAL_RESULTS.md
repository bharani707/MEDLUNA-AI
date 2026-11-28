# Verified results and limitations
All datasets below are authored synthetic cases, not independent clinical samples. Historical evidence: EVALUATION.md, TRANSFORMER_EXPERIMENTS.md, DEPLOYMENT.md, UI_UX.md.
| Experiment | Result | Scope |
|---|---|---|
| Keyword classification | 8/12, weighted F1 0.6944 | Six categories |
| TF-IDF logistic regression | 10/12, weighted F1 0.8278 | Same challenge set |
| Frozen BioBERT | 11/12, macro F1 0.9111 | Separate 12 train/12 test experiment |
| Frozen ClinicalBERT | 11/12, macro F1 0.9111 | Same frozen encoder experiment |
| Frozen LayoutLMv3 | 9/12, macro F1 0.6889 | Neutral boxes, no images |
| Biomedical NER | Precision 1, recall 0.8, F1 0.8889 | Five gold spans |
| OCR | 24/24 readable, mean CER 0.4621%, WER 2.7778% | Four synthetic conditions |
| Lab extraction | 22 TP, 0 FP/FN, 19/19 exact sets | 19 authored PDFs |
| Medication extraction | 9 TP, 0 FP/FN | Authored cases |
| Metadata extraction | 5 TP, 0 FP/FN | Authored cases |
| RAG retrieval/abstention | 5/6 | Experimental |
| RAG exact answer/abstention | 4/6 | Experimental |
| Repository CRUD | 192/192 each SQLite and PostgreSQL | Not sustained load |
| Protected API | 10 HTTP 200, 86 HTTP 429 per database | Rate limiter, not capacity |
| Compose HTTP smoke | Baseline 30.024898 ms, model 110.671677 ms | Individual synthetic requests |
| Final regression | 109 passed, one warning, 3.46 s | abf2e91 |
| Browser acceptance | JWT and key both passed | Chromium synthetic PDFs |
| Security | Audit passed, no known dependency vulnerabilities reported | Point-in-time |
## Evidence links
- Frozen encoders: https://github.com/bharani707/MEDLUNA-AI/actions/runs/46156296890
- RAG: https://github.com/bharani707/MEDLUNA-AI/actions/runs/46155600672
- Extraction/API: https://github.com/bharani707/MEDLUNA-AI/actions/runs/46155766898
- Compose: https://github.com/bharani707/MEDLUNA-AI/actions/runs/46158255347
- Final regression: https://github.com/bharani707/MEDLUNA-AI/actions/runs/46164500727
- Browser: https://github.com/bharani707/MEDLUNA-AI/actions/runs/46164500795
- Security: https://github.com/bharani707/MEDLUNA-AI/actions/runs/46164500738
No aggregate accuracy is calculated across unrelated tasks. No clinical validation, sustained production throughput, independent security certification or full visual layout evaluation.
