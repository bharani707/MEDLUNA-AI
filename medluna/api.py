"""Local academic API. Only synthetic or approved de-identified documents."""
import os
from sqlalchemy.engine import URL
from medluna.database import Repository
from threading import BoundedSemaphore
import secrets
import jwt
from medluna.security import read_token, valid_signature, suspicious_instruction
from fastapi import Request
from fastapi.responses import JSONResponse
import uuid

from datetime import datetime, timezone
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends, Query
from fastapi.security import APIKeyHeader
from medluna.agents import Orchestrator

MAX_BYTES=20*1024*1024
key_header=APIKeyHeader(name="X-API-Key",auto_error=False)

def create_app(db_path=None, api_key=None, database_url=None, encoder=None, generator=None):
    app=FastAPI(title="MEDLUNA-AI",version="0.1.0")
    path=db_path or os.getenv("MEDLUNA_DB","medluna-local.sqlite3")
    repo=Repository(database_url or os.getenv("MEDLUNA_DATABASE_URL") or URL.create("sqlite",database=path))
    slots=BoundedSemaphore(2)
    managed=bool(database_url or os.getenv("MEDLUNA_DATABASE_URL"))
    def prepare():
        if not managed: repo.initialize()
    def authorize(request:Request,key=Depends(key_header)):
        secret=os.getenv('MEDLUNA_JWT_SECRET')
        if secret:
            auth=request.headers.get('Authorization','')
            try:
                if not auth.startswith('Bearer '): raise ValueError('missing token')
                role=read_token(auth[7:],secret)['role']
            except (ValueError,jwt.PyJWTError): raise HTTPException(401,'Unauthorized')
            allowed={'GET':{'reader','operator','admin'},'POST':{'operator','admin'},'DELETE':{'admin'}}
            if role not in allowed.get(request.method,set()): raise HTTPException(403,'Forbidden')
            return
        expected=api_key or os.getenv("MEDLUNA_API_KEY")
        if not expected:
            raise HTTPException(503,"API key not configured")
        if not key or not secrets.compare_digest(key.encode(),expected.encode()):
            raise HTTPException(401,"Unauthorized")
    @app.middleware("http")
    async def security_headers(request,call_next):
        length=request.headers.get("content-length")
        if length and (not length.isdecimal() or int(length)>MAX_BYTES+65536):
            response=JSONResponse({"detail":"Request too large"},status_code=413)
        else:
            response=await call_next(request)
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Cache-Control"]="no-store"
        response.headers["Referrer-Policy"]="no-referrer"
        response.headers["X-Frame-Options"]="DENY"
        return response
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
        if not valid_signature(name,data): raise HTTPException(422,"Invalid file signature")
        if suspicious_instruction(question): raise HTTPException(400,"Unsupported question")
        if not slots.acquire(blocking=False): raise HTTPException(429,"Processing capacity reached")
        try:
            result=Orchestrator().run(data,name,approved=True,question=question or None,interoperability=interoperability,claims=claims,encoder=encoder,generator=generator)
        finally:
            slots.release()
        if result["status"]!="needs_human_review":
            raise HTTPException(422,"Document processing failed")
        ident=str(uuid.uuid4())
        prepare()
        repo.add(id=ident,created_at=datetime.now(timezone.utc).isoformat(),status=result["status"],size_bytes=len(data))
        return {"id":ident,"result":result}
    @app.get("/v1/documents",dependencies=[Depends(authorize)])
    def list_documents(limit:int=Query(100,ge=1,le=100),offset:int=Query(0,ge=0,le=10000),status:str|None=Query(None,max_length=40)):
        prepare()
        return repo.list(limit,offset,status)
    @app.get("/v1/documents/{ident}",dependencies=[Depends(authorize)])
    def get_document(ident:str):
        prepare()
        row=repo.get(ident)
        if row is None: raise HTTPException(404,"Not found")
        return row
    @app.delete("/v1/documents/{ident}",dependencies=[Depends(authorize)])
    def delete_document(ident:str):
        prepare()
        count=repo.delete(ident)
        if not count: raise HTTPException(404,"Not found")
        return {"deleted":True}
    return app

app=create_app()
