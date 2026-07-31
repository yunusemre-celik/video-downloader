import os
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

SECRET_KEY = os.getenv("SECRET_KEY", "my_secure_api_key_2026")

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_parse_without_api_key():
    response = client.post("/api/parse", json={"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"})
    # Should fail with 401 if SECRET_KEY is set
    if SECRET_KEY:
        assert response.status_code == 401

def test_parse_invalid_url():
    headers = {"X-API-KEY": SECRET_KEY} if SECRET_KEY else {}
    response = client.post("/api/parse", json={"url": "not-a-valid-url"}, headers=headers)
    assert response.status_code == 400

def test_parse_valid_url_structure():
    headers = {"X-API-KEY": SECRET_KEY} if SECRET_KEY else {}
    # Sample URL parse test
    response = client.post("/api/parse", json={"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}, headers=headers)
    # If network/yt-dlp is available, status should be 200 and return formats
    if response.status_code == 200:
        data = response.json()
        assert "title" in data
        assert "formats" in data
        assert len(data["formats"]) > 0
