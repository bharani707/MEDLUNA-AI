from types import SimpleNamespace
from medluna.pipeline import document_question

def test_approval_before_parse(monkeypatch):
    def fail(*args):
        raise AssertionError("parser must not run")
    monkeypatch.setattr("medluna.pipeline.extract_document_text",fail)
    assert document_question(b"x","x.pdf","question")["status"]=="approval_required"

def test_document_rag(monkeypatch):
    monkeypatch.setattr("medluna.pipeline.extract_document_text",lambda *a: SimpleNamespace(text="[Page 2]\nHemoglobin 12 g/dL"))
    r=document_question(b"x","x.pdf","hemoglobin",approved=True,encoder=lambda rows:[[1,0] for _ in rows],generator=lambda _: "12 g/dL")
    assert r["answer"]=="12 g/dL" and r["sources"][0]["page"]==2
