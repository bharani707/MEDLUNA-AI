from pathlib import Path
from streamlit.testing.v1 import AppTest
from unittest.mock import patch

def test_overview_and_navigation():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    assert not app.exception
    assert any(t.value=="Medical document intelligence" for t in app.title)
    app.radio[0].set_value("Analyze document").run()
    assert not app.exception
    next(b for b in app.button if b.label=="Analyze document").click().run()
    assert any("confirm approval" in e.value for e in app.error)

def test_history_uses_backend():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    app.radio[0].set_value("Document history").run()
    with patch("httpx.Client.request") as request:
        request.return_value.is_success=True
        request.return_value.json.return_value=[{"id":"synthetic","status":"needs_human_review"}]
        next(b for b in app.button if b.label=="Load metadata").click().run()
        assert request.call_args.args[:2]==("GET","/v1/documents")
    assert not app.exception
    assert len(app.dataframe)==1

def test_privacy_navigation():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    app.radio[0].set_value("Privacy & access").run()
    assert not app.exception
    assert len(app.text_input)==2
