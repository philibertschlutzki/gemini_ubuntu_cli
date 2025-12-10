"""
Integration tests.
"""

import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.config import settings

client = TestClient(app)

def test_full_flow():
    # 1. Check health
    r1 = client.get("/api/v1/health")
    assert r1.status_code == 200

    # 2. Execute command
    r2 = client.post(
        "/api/v1/execute",
        json={"request": "check disk usage", "api_key": settings.API_KEY}
    )
    assert r2.status_code == 200
    data = r2.json()
    assert data["status"] == "success"

    # 3. Check history
    r3 = client.get(f"/api/v1/history?api_key={settings.API_KEY}")
    assert r3.status_code == 200
    history = r3.json()
    assert len(history) > 0
    assert history[0]["command_key"] == "disk_usage"
