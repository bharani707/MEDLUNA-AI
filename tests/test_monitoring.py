from fastapi.testclient import TestClient
from medluna.api import create_app
def test_metrics(tmp_path):
    with TestClient(create_app(str(tmp_path/"metrics.sqlite3"),"synthetic-key")) as c:
        assert c.get("/health").status_code==200
        assert c.get("/metrics").status_code==401
        r=c.get("/metrics",headers={"X-API-Key":"synthetic-key"})
        assert r.status_code==200
        assert 'medluna_http_requests_total{status="200"} 1' in r.text
        assert 'medluna_http_requests_total{status="401"} 1' in r.text
        assert "synthetic-key" not in r.text
