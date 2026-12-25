"""API smoke tests that do not call the Claude API."""
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_serves_portfolio():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Reconciliation" in response.text


def test_reconcile_rejects_non_pdf():
    response = client.post(
        "/api/reconcile",
        files={
            "ca_pdf": ("ca.txt", b"not a pdf", "text/plain"),
            "contractor_pdf": ("con.txt", b"not a pdf", "text/plain"),
        },
    )
    assert response.status_code == 400
