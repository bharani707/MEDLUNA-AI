import fitz
import pytest
from fastapi.testclient import TestClient
from medluna.api import create_app

@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(str(tmp_path/"test.sqlite3"),"test-key"))

HEADERS={"X-API-Key":"test-key"}

def pdf():
    with fitz.open() as d:
        d.new_page().insert_text((72,72),"Synthetic laboratory report\nHemoglobin: 12 g/dL")
        return d.tobytes()

def test_health(client):
    assert client.get("/health").status_code==200

def test_auth(client):
    assert client.get("/v1/documents").status_code==401
    assert client.get("/v1/documents",headers={"X-API-Key":"wrong"}).status_code==401

def test_lifecycle(client):
    r=client.post("/v1/documents",headers=HEADERS,files={"file":("synthetic.pdf",pdf(),"application/pdf")},data={"approved":"true","interoperability":"true"})
    assert r.status_code==200,r.text
    body=r.json()
    assert body["result"]["interoperability"]["fhir"]["entry"]
    ident=body["id"]
    row=client.get("/v1/documents/"+ident,headers=HEADERS).json()
    assert set(row)=={"id","created_at","status","size_bytes"}
    assert len(client.get("/v1/documents",headers=HEADERS).json())==1
    assert client.delete("/v1/documents/"+ident,headers=HEADERS).status_code==200
    assert client.get("/v1/documents/"+ident,headers=HEADERS).status_code==404

@pytest.mark.parametrize("name,data,approved,status",[("x.pdf",b"x","false",400),("x.exe",b"x","true",415),("x.pdf",b"","true",400),("x.pdf",b"invalid","true",422)])
def test_invalid(client,name,data,approved,status):
    r=client.post("/v1/documents",headers=HEADERS,files={"file":(name,data)},data={"approved":approved})
    assert r.status_code==status,r.text

def test_unconfigured(tmp_path,monkeypatch):
    monkeypatch.delenv("MEDLUNA_API_KEY",raising=False)
    c=TestClient(create_app(str(tmp_path/"db.sqlite3")))
    assert c.get("/v1/documents").status_code==503


def test_pagination(client):
    for _ in range(2):
        assert client.post("/v1/documents",headers=HEADERS,files={"file":("x.pdf",pdf())},data={"approved":"true"}).status_code==200
    first=client.get("/v1/documents?limit=1",headers=HEADERS).json()
    second=client.get("/v1/documents?limit=1&offset=1",headers=HEADERS).json()
    assert len(first)==len(second)==1 and first[0]["id"]!=second[0]["id"]
    assert client.get("/v1/documents?status=unknown",headers=HEADERS).json()==[]
    assert client.get("/v1/documents?limit=101",headers=HEADERS).status_code==422
