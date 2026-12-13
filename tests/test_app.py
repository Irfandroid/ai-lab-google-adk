from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_page():
    assert client.get("/").status_code == 200

def test_rate_tool_called():
    response = client.post("/run", data={"question": "What is the USD rate in rupiah?"})
    assert response.status_code == 200
    assert "16,250" in response.text
    assert "USD" in response.text
