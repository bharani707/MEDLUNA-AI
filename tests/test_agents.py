from types import SimpleNamespace
from medluna.agents import Orchestrator

def make():
    return Orchestrator(parser=lambda *a:SimpleNamespace(text="[Page 2]\nHemoglobin 12 g/dL",pages=[],warnings=[]),classifier=lambda t:{"label":"lab"},extractor=lambda t:{"value":12},validator=lambda f:[])

def test_unapproved():
    r=make().run(b"x","x.pdf")
    assert r["status"]=="processing_failed"
    assert [x["agent"] for x in r["trace"]]==["intake"]

def test_route():
    r=make().run(b"x","x.pdf",approved=True)
    assert r["review_required"]
    assert [x["agent"] for x in r["trace"]]==["intake","ocr","classification","extraction","validation","review"]

def test_question():
    r=make().run(b"x","x.pdf",approved=True,question="hemoglobin",encoder=lambda rows:[[1,0] for _ in rows],generator=lambda _: "12 g/dL")
    assert r["qa"]["answer"]=="12 g/dL"
    assert r["qa"]["sources"][0]["page"]==2

def test_parser_failure():
    def fail(*a): raise RuntimeError("private data")
    r=Orchestrator(parser=fail).run(b"x","x.pdf",approved=True)
    assert r["status"]=="processing_failed"
    assert r["trace"][-1]["error_type"]=="RuntimeError"
    assert "private data" not in str(r)
