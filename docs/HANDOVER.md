# Final technical handover
## Installation
Use Python 3.11, Git and Tesseract on PATH. Clone the repository, create and activate a virtual environment, install requirements.txt. Set the same generated MEDLUNA_API_KEY in both terminals, unset MEDLUNA_JWT_SECRET for shared-key mode. Start python -m uvicorn medluna.api:app --host 127.0.0.1 --port 8000 and streamlit run app.py --server.address 127.0.0.1. Check /health and open localhost:8501. For JWT mode set a secret of at least 32 bytes on API, temporarily set MEDLUNA_ALLOW_REGISTRATION=1, register via POST /v1/auth/register, disable registration and restart API, then sign in through Privacy & access. Never commit secrets.
## Docker
Set POSTGRES_PASSWORD, MEDLUNA_DATABASE_URL=postgresql+psycopg://medluna:<URL-encoded-password>@db:5432/medluna and MEDLUNA_API_KEY in local ignored .env. docker compose up -d --build; docker compose ps; curl http://127.0.0.1:8000/health. Compose migrates before starting API. UI runs separately on host with same key. docker compose down preserves volume; never use -v unless intentional deletion. See DEPLOYMENT.md for monitoring, model overlay and CI restore evidence. No production restore procedure certified.
## API reference
Open /docs for interactive schema. GET /health public. POST /v1/auth/register and /login accept username/password form fields; registration disabled by default, creates operator. Login returns bearer token. Protected routes use X-API-Key or Authorization: Bearer token (JWT takes precedence).
| Method and route | Input / output |
|---|---|
| POST /v1/documents | multipart file, approved=true, optional question (500 chars), interoperability, claims; returns id and result |
| GET /v1/documents | limit 1–100, offset 0–10000, optional status; owner metadata |
| GET /v1/documents/{ident} | owner metadata or 404 |
| DELETE /v1/documents/{ident} | admin, owner-scoped deletion |
| POST /v1/retention | admin, days 1–365, global metadata/audit purge |
| GET /metrics | authenticated aggregate counters |
Reader GET, operator GET/POST, admin GET/POST/DELETE; retention admin only. Use PDF/PNG/JPG/JPEG for documented UI path; max 20 MiB. Errors 400 invalid input, 401 auth, 403 permission, 413 size, 415 format, 422 processing/signature, 429 limiter/capacity, 503 configuration. Metadata only in history.
## Security report
Argon2 password hashing, HS256 JWT 15-minute expiry, owner scope, signature/size checks, optional Fernet audit encryption, heuristic redaction and injection checks. Registration/login/process share per-IP 10/minute limiter; two processing slots. No guaranteed anonymization, token revocation, distributed rate limiter, full DB encryption or independent audit. Use loopback and synthetic data only. Do not expose shared key mode publicly.
## Testing report
pytest -q; browser workflow uses real Chromium and both auth modes. Final accepted commit abf2e91: 109 passed, one warning, 3.46s; browser 46164500795 both passed; security 46164500738 passed. Compose 46158255347 passed strict API image scans, OCR, migrations, populated restore and monitoring. See FINAL_RESULTS.md for experimental denominators. These are historical verified runs, not fresh execution of this documentation.
## Demo
Generate two synthetic PDFs with PyMuPDF, text Laboratory Report and Hemoglobin: 12 g/dL / 13 g/dL. Upload first, wait for Ready to analyze, confirm approval, analyze, inspect source and highlight, export JSON. Repeat second, inspect Compare for reported_value_changed and distinct IDs. Open history, clear session; JWT metadata request must reject. No clinical interpretation. If upload fails check backend, key, format, approval and rate limit. If OCR fails check Tesseract and scan quality.
## Handover
Repository https://github.com/bharani707/MEDLUNA-AI; accepted application commit abf2e915664d8657eaef094f95fb368b0a6a8b30. Preserve model revisions and synthetic dataset manifests; do not commit weights, secrets or patient data. Project license not selected. Final academic documents require institutional formatting and student/guide details. Stage 15 acceptance remains pending final artifact review.
