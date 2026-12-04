import os

# Must be set before app.main is imported so auth config is deterministic.
os.environ["INVENTORY_SECRET_KEY"] = "test-only-secret-key-not-for-production"
os.environ["INVENTORY_DEMO_USERNAME"] = "demo"
os.environ["INVENTORY_DEMO_PASSWORD"] = "test-password"

import pytest
from fastapi.testclient import TestClient

from app.main import app, configure_database

TEST_USERNAME = os.environ["INVENTORY_DEMO_USERNAME"]
TEST_PASSWORD = os.environ["INVENTORY_DEMO_PASSWORD"]


@pytest.fixture()
def db_url(tmp_path):
    return f"sqlite:///{tmp_path / 'inventory.db'}"


@pytest.fixture()
def client(db_url):
    configure_database(db_url)
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def auth_headers(client):
    login = client.post(
        "/token",
        data={"username": TEST_USERNAME, "password": TEST_PASSWORD},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
