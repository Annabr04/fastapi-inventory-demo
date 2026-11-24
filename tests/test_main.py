from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Inventory Demo API is running"

def test_list_items():
    response = client.get("/items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_login_and_create_item():
    # Login
    login = client.post(
        "/token",
        data={"username": "demo", "password": "password123"}
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    # Create item with token
    response = client.post(
        "/items",
        json={"name": "Test Item", "price": 9.99, "in_stock": True},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Item"
    assert "id" in data
