import pytest
from starlette.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_tenant():
    response = client.post("/api/tenants", json={"name": "Jane Doe", "email": "jane@example.com"})
    assert response.status_code == 201
    assert response.json()["email"] == "jane@example.com"
