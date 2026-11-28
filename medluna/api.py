"""Local academic API. Only synthetic or approved de-identified documents."""
import os
import time
import json
from threading import Lock
from datetime import timedelta
from medluna.security import hash_password, verify_password, issue_token, encrypt_text
from sqlalchemy.exc import IntegrityError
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
    metrics_lock=Lock()
    metrics={}
    attempts={}
    lock=Lock()
    def throttle(request):
        host=request.client.host if request.client else "unknown"
        now=time.monotonic()
        with lock:
            for k,v in list(attempts.items()):
                if now-v[0]>=60: del attempts[k]
            if host not in attempts and len(attempts)>=4096: raise HTTPException(429,"Capacity reached")
            start,count=attempts.get(host,(now,0))
            if count>=10: raise HTTPException(429,"Too many requests")
            attempts[host]=(start,count+1)
    def audit(event,subject):
        key=os.getenv("MEDLUNA_AUDIT_KEY")
        if key:
            repo.audit(str(uuid.uuid4()),datetime.now(timezone.utc).isoformat(),encrypt_text(json.dumps({"event":event,"subject":subject}),key.encode()).decode())
    def authorize(request:Request,key=Depends(key_header)):
        secret=os.getenv('MEDLUNA_JWT_SECRET')
        if secret:
            auth=request.headers.get('Authorization','')
            try:
                if not auth.startswith('Bearer '): raise ValueError('missing token')
                claims=read_token(auth[7:],secret)
                role=claims['role']
            except (ValueError,jwt.PyJWTError): raise HTTPException(401,'Unauthorized')
            allowed={'GET':{'reader','operator','admin'},'POST':{'operator','admin'},'DELETE':{'admin'}}
            if role not in allowed.get(request.method,set()): raise HTTPException(403,'Forbidden')
            request.state.owner=claims['sub']
            request.state.role=role
            return
        expected=api_key or os.getenv("MEDLUNA_API_KEY")
        if not expected:
            raise HTTPException(503,"API key not configured")
        if not key or not secrets.compare_digest(key.encode(),expected.encode()):
            raise HTTPException(401,"Unauthorized")
        request.state.owner="local"
        request.state.role="admin"
    @app.middleware("http")
    async def security_headers(request,call_next):
        started=time.perf_counter()
        length=request.headers.get("content-length")
        if length and (not length.isdecimal() or int(length)>MAX_BYTES+65536):
            response=JSONResponse({"detail":"Request too large"},status_code=413)
        else:
            response=await call_next(request)
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Cache-Control"]="no-store"
        response.headers["Referrer-Policy"]="no-referrer"
        response.headers["X-Frame-Options"]="DENY"
        with metrics_lock:
            status=str(response.status_code)
            count,total=metrics.get(status,(0,0.0))
            metrics[status]=(count+1,total+time.perf_counter()-started)
        return response
    @app.get("/metrics",dependencies=[Depends(authorize)])
    def metrics_endpoint():
        from fastapi.responses import PlainTextResponse
        with metrics_lock:
            lines=["# TYPE medluna_http_requests_total counter","# TYPE medluna_http_request_duration_seconds_sum counter"]
            for status,(count,total) in sorted(metrics.items()):
                lines.extend([f'medluna_http_requests_total{{status="{status}"}} {count}',f'medluna_http_request_duration_seconds_sum{{status="{status}"}} {total}'])
        return PlainTextResponse("\n".join(lines)+"\n")
    @app.post("/v1/auth/register")
    def register(request:Request,username:str=Form(...),password:str=Form(...)):
        throttle(request)
        if not os.getenv("MEDLUNA_JWT_SECRET") or os.getenv("MEDLUNA_ALLOW_REGISTRATION")!="1": raise HTTPException(403,"Registration disabled")
        if not username.isascii() or not username.isalnum() or not 3<=len(username)<=64 or username=="local": raise HTTPException(400,"Invalid username")
        try: encoded=hash_password(password)
        except ValueError: raise HTTPException(400,"Invalid password")
        prepare()
        try: repo.add_user(username,encoded,"operator")
        except IntegrityError: raise HTTPException(409,"Account unavailable")
        audit("register",username)
        return {"registered":True}
    @app.post("/v1/auth/login")
    def login(request:Request,username:str=Form(...),password:str=Form(...)):
        throttle(request)
        secret=os.getenv("MEDLUNA_JWT_SECRET")
        if not secret or len(secret.encode())<32: raise HTTPException(503,"Authentication unavailable")
        prepare()
        row=repo.user(username)
        if not row or not verify_password(row[0],password): raise HTTPException(401,"Unauthorized")
        audit("login",username)
        return {"access_token":issue_token(username,row[1],secret),"token_type":"bearer"}
    @app.post("/v1/retention",dependencies=[Depends(authorize)])
    def retention(request:Request,days:int=Query(30,ge=1,le=365)):
        if request.state.role!="admin": raise HTTPException(403,"Forbidden")
        prepare()
        return repo.purge((datetime.now(timezone.utc)-timedelta(days=days)).isoformat())
    @app.get("/health")
    def health():
        return {"status":"ok","scope":"academic prototype"}
    @app.post("/v1/documents",dependencies=[Depends(authorize)])
    def process(request:Request,file:UploadFile=File(...),approved:bool=Form(False),question:str=Form(""),interoperability:bool=Form(False),claims:bool=Form(False)):
        throttle(request)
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
            result=Orchestrator().run(data,name,approved=True,question=question or None,interoperability=interoperability,claims=claims,encoder=encoder,generator=generator,privacy=True)
        finally:
            slots.release()
        if result["status"]!="needs_human_review":
            raise HTTPException(422,"Document processing failed")
        ident=str(uuid.uuid4())
        prepare()
        repo.add(id=ident,created_at=datetime.now(timezone.utc).isoformat(),status=result["status"],size_bytes=len(data),owner=request.state.owner)
        audit("process",request.state.owner)
        return {"id":ident,"result":result}
    @app.get("/v1/documents",dependencies=[Depends(authorize)])
    def list_documents(request:Request,limit:int=Query(100,ge=1,le=100),offset:int=Query(0,ge=0,le=10000),status:str|None=Query(None,max_length=40)):
        prepare()
        return repo.list(limit,offset,status,request.state.owner)
    @app.get("/v1/documents/{ident}",dependencies=[Depends(authorize)])
    def get_document(request:Request,ident:str):
        prepare()
        row=repo.get(ident,request.state.owner)
        if row is None: raise HTTPException(404,"Not found")
        return row
    @app.delete("/v1/documents/{ident}",dependencies=[Depends(authorize)])
    def delete_document(request:Request,ident:str):
        prepare()
        count=repo.delete(ident,request.state.owner)
        if not count: raise HTTPException(404,"Not found")
        audit("delete",request.state.owner)
        return {"deleted":True}
    return app

app=create_app()
