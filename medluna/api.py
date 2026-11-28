"""Local academic API. Only synthetic or approved de-identified documents."""
import os
import sqlite3
import secrets
import uuid
from contextlib import closing
from datetime import datetime, timezone
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.security import APIKeyHeader
from medluna.agents import Orchestrator

MAX_BYTES=20*1024*1024
key_header=APIKeyHeader(name="X-API-Key",auto_error=False)

def create_app(db_path=None, api_key=None):
    app=FastAPI(title="MEDLUNA-AI",version="0.1.0")
    path=db_path or os.getenv("MEDLUNA_DB","medluna-local.sqlite3")
    def connect():
        db=sqlite3.connect(path,timeout=5)
        db.row_factory=sqlite3.Row
        db.execute("CREATE TABLE IF NOT EXISTS documents (id TEXT PRIMARY KEY, created_at TEXT NOT NULL, status TEXT NOT NULL, size_bytes INTEGER NOT NULL)")
        return db
    def authorize(key=Depends(key_header)):
        expected=api_key or os.getenv("MEDLUNA_API_KEY")
        if not expected:
            raise HTTPException(503,"API key not configured")
        if not key or not secrets.compare_digest(key.encode(),expected.encode()):
            raise HTTPException(401,"Unauthorized")
    @app.get("/health")
    def health():
        return {"status":"ok","scope":"academic prototype"}
    @app.post("/v1/documents",dependencies=[Depends(authorize)])
    def process(file:UploadFile=File(...),approved:bool=Form(False),question:str=Form(""),interoperability:bool=Form(False),claims:bool=Form(False)):
        if not approved: raise HTTPException(400,"Approval required")
        if len(question)>500: raise HTTPException(400,"Question too long")
        name=file.filename or ""
        if not name.lower().endswith((".pdf",".png",".jpg",".jpeg",".tif",".tiff",".webp")):
            raise HTTPException(415,"Unsupported format")
        data=file.file.read(MAX_BYTES+1)
        if not data: raise HTTPException(400,"Empty document")
        if len(data)>MAX_BYTES: raise HTTPException(413,"Document too large")
        result=Orchestrator().run(data,name,approved=True,question=question or None,interoperability=interoperability,claims=claims)
        if result["status"]!="needs_human_review":
            raise HTTPException(422,"Document processing failed")
        ident=str(uuid.uuid4())
        with closing(connect()) as db, db:
            db.execute("INSERT INTO documents VALUES (?,?,?,?)",(ident,datetime.now(timezone.utc).isoformat(),result["status"],len(data)))
        return {"id":ident,"result":result}
    @app.get("/v1/documents",dependencies=[Depends(authorize)])
    def list_documents():
        with closing(connect()) as db:
            return [dict(row) for row in db.execute("SELECT * FROM documents ORDER BY created_at DESC LIMIT 100")]
    @app.get("/v1/documents/{ident}",dependencies=[Depends(authorize)])
    def get_document(ident:str):
        with closing(connect()) as db:
            row=db.execute("SELECT * FROM documents WHERE id=?",(ident,)).fetchone()
        if row is None: raise HTTPException(404,"Not found")
        return dict(row)
    @app.delete("/v1/documents/{ident}",dependencies=[Depends(authorize)])
    def delete_document(ident:str):
        with closing(connect()) as db, db:
            count=db.execute("DELETE FROM documents WHERE id=?",(ident,)).rowcount
        if not count: raise HTTPException(404,"Not found")
        return {"deleted":True}
    return app

app=create_app()
