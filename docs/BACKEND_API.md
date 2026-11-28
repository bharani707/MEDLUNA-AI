# Stage 10: local backend

Install requirements.txt, set MEDLUNA_API_KEY to a strong random secret and run python -m uvicorn medluna.api:app --host 127.0.0.1 --port 8000. Swagger at /docs. Set MEDLUNA_DB to a private local SQLite file if desired. Only synthetic or approved de-identified documents.

GET /health is public. All /v1/documents endpoints require X-API-Key. POST multipart file, approved=true, optional question, interoperability and claims flags; returns processing results immediately. GET collection returns up to 100 metadata records; GET by ID retrieves metadata; DELETE by ID removes metadata. Database stores UUID, UTC creation timestamp, status and byte size only. No original document, filename, extracted content or questions persisted by application database. Multipart parsing may temporarily spool uploads to disk. No guarantee of secure deletion.

20 MiB application-level file limit; upstream request size limits, concurrency controls, parser isolation, TLS, per-user authorization, migrations, PostgreSQL and production deployment are not implemented. Shared key is local single-operator access, not multi-tenant authentication. API currently uses lexical retrieval, not configured pretrained models. No clinical or billing use. CI verification pending.
