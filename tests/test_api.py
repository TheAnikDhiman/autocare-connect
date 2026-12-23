import pytest
from fastapi.testclient import TestClient

from app.main import app

URL = "/api/v1/repair-status"
TOKEN = "local-test-only-" * 3
AUTH = {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTOCARE_API_TOKEN", TOKEN)
    monkeypatch.setenv("AUTOCARE_DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as session:
        yield session


def test_public_routes(client):
    assert client.get("/health").json()["status"] == "healthy"
    assert client.get("/").status_code == 200
    assert URL in client.get("/openapi.json").json()["paths"]


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}])
def test_unauthorized(client, headers):
    assert client.post(URL, headers=headers, json={"job_card_id": "AC-1001"}).status_code == 401


def test_lookup(client):
    response = client.post(URL, headers=AUTH, json={"job_card_id": "AC-1001"})
    assert response.status_code == 200
    assert response.json() == {
        "demo": True, "job_card_id": "AC-1001", "vehicle": "Hyundai Creta",
        "status": "in_progress", "progress_percent": 75,
        "current_stage": "AC performance testing",
    }


@pytest.mark.parametrize("card, code", [("AC-9999", 404), ("bad", 422)])
def test_errors(client, card, code):
    assert client.post(URL, headers=AUTH, json={"job_card_id": card}).status_code == code


QUOTE = "/api/v1/service-estimate"
BASE = {"model": "Creta", "fuel": "Petrol", "package": "standard"}


def test_estimate_auth(client):
    assert client.post(QUOTE, json=BASE).status_code == 401


def test_no_double_charge(client):
    request = {**BASE, "extras": ["brake_inspection", "ac_inspection", "ac_inspection"]}
    result = client.post(QUOTE, headers=AUTH, json=request).json()
    assert result["items"] == {"standard": 4999, "brake_inspection": 0, "ac_inspection": 499}
    assert result["total_inr"] == 5498


@pytest.mark.parametrize("model,package,total", [
    ("Swift", "basic", 2499), ("i20", "standard", 3999),
    ("City", "basic", 2999), ("Dzire", "standard", 4499),
    ("Nexon", "basic", 3499), ("Creta", "standard", 4999),
])
def test_package_prices(client, model, package, total):
    payload = {"model": model, "fuel": "diesel", "package": package}
    assert client.post(QUOTE, headers=AUTH, json=payload).json()["total_inr"] == total


@pytest.mark.parametrize("change", [
    {"fuel": "electric"}, {"model": "unknown"}, {"discount": 50},
    {"extras": ["brake_pads"]}, {"package": "custom"},
])
def test_unquotable(client, change):
    assert client.post(QUOTE, headers=AUTH, json={**BASE, **change}).status_code == 422


STOCK = "/api/v1/parts-availability"
PART = {"model": "Creta", "part": "Brake Pads"}


def test_inventory_requires_auth(client):
    assert client.post(STOCK, json=PART).status_code == 401


@pytest.mark.parametrize("quantity,status", [(1, "available"), (2, "available"), (3, "insufficient_stock")])
def test_inventory_read_only(client, quantity, status):
    for _ in range(2):
        r = client.post(STOCK, headers=AUTH, json={**PART, "quantity": quantity})
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == status
        assert data["in_stock"] == 2 and data["unit"] == "set"


def test_zero_is_not_unknown(client):
    r = client.post(STOCK, headers=AUTH, json={"model": "creta", "part": "ac_filter"})
    assert r.json()["status"] == "out_of_stock"
    assert client.post(STOCK, headers=AUTH, json={**PART, "model": "unknown"}).status_code == 404


@pytest.mark.parametrize("change", [
    {"quantity": 0}, {"quantity": -1}, {"quantity": True}, {"quantity": 101},
    {"part": "engine"}, {"reserve": True},
])
def test_inventory_invalid(client, change):
    assert client.post(STOCK, headers=AUTH, json={**PART, **change}).status_code == 422


def test_restart_keeps_stock_changes(client):
    import sqlite3
    from contextlib import closing
    from app.core.database import initialize

    path = app.state.settings.db_path
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE demo_parts SET stock = 7 WHERE model='creta' AND part='brake_pads'")
    initialize(path)
    assert client.post(STOCK, headers=AUTH, json=PART).json()["in_stock"] == 7
