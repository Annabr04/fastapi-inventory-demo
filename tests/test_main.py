from pathlib import Path

from tests.conftest import TEST_USERNAME

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Inventory Demo API is running"


def test_list_items(client):
    response = client.get("/items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_login_and_create_item(client, auth_headers):
    response = client.post(
        "/items",
        json={"name": "Test Item", "price": 9.99, "in_stock": True},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Item"
    assert "id" in data


def test_login_rejects_wrong_password(client):
    response = client.post(
        "/token",
        data={"username": TEST_USERNAME, "password": "wrong-password"},
    )
    assert response.status_code == 400


def test_create_item_requires_auth(client):
    response = client.post(
        "/items",
        json={"name": "Widget", "price": 1.0, "in_stock": True},
    )
    assert response.status_code in (401, 403)


def test_tests_do_not_create_repo_inventory_db(client, auth_headers):
    db_path = REPO_ROOT / "inventory.db"
    assert not db_path.exists()
    client.get("/items")
    client.post(
        "/items",
        json={"name": "Temp Item", "price": 2.5, "in_stock": True},
        headers=auth_headers,
    )
    assert not db_path.exists()
