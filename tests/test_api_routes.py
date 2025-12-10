"""
Tests for API Routes.
"""

from fastapi.testclient import TestClient
from src.main import app
from src.config import settings

client = TestClient(app)

def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_execute_command_unauthorized():
    response = client.post(
        "/api/v1/execute",
        json={"request": "check disk", "api_key": "wrong-key"}
    )
    assert response.status_code == 403

def test_execute_command_success():
    # We rely on the mock behavior in gemini_interface when key is mock-api-key
    response = client.post(
        "/api/v1/execute",
        json={"request": "check disk usage", "api_key": settings.API_KEY}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["command_executed"] == "df -h"

def test_quota_endpoint():
    response = client.get(f"/api/v1/quota?api_key={settings.API_KEY}")
    assert response.status_code == 200
    assert "allowed" in response.json()
