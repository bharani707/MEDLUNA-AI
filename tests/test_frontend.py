from streamlit.testing.v1 import AppTest
from unittest.mock import patch

def test_overview_and_navigation():
    app=AppTest.from_file("app.py").run()
    assert not app.exception
    assert app.title[-1].value=="Medical document intelligence"
    app.radio[0].set_value("Analyze document").run()
    assert not app.exception
    app.button[-1].click().run()
    assert any("confirm approval" in e.value for e in app.error)

def test_history_uses_backend():
    app=AppTest.from_file("app.py").run()
    app.radio[0].set_value("Document history").run()
    with patch("httpx.Client.request") as request:
        request.return_value.is_success=True
        request.return_value.json.return_value=[{"id":"synthetic","status":"needs_human_review"}]
        app.button[-1].click().run()
        assert request.call_args.args[:2]==("GET","/v1/documents")
    assert not app.exception
    assert len(app.dataframe)==1

def test_privacy_navigation():
    app=AppTest.from_file("app.py").run()
    app.radio[0].set_value("Privacy & access").run()
    assert not app.exception
    assert len(app.text_input)==2
