"""
tests/test_health.py

Tests for GET /health endpoint.
"""


def test_health_check_returns_200(client):
    """Health endpoint should return HTTP 200 with status ok."""
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["data"]["status"] == "ok"
    assert data["data"]["database"] == "connected"
    assert "timestamp" in data["data"]
    assert "version" in data["data"]
