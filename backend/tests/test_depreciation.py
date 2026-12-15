import sys
import os
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_data.db")

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.session import engine, Base, SessionLocal
from app.services.auth_service import create_admin_if_needed
from app.services.depreciation_service import calculate_depreciation


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    create_admin_if_needed(db, "admin123")
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_token(client):
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    return resp.json()["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_calculate_new_asset():
    calc = calculate_depreciation(10000.0, date.today().isoformat(), 25.0)
    assert calc["residual_value"] == 10000.0
    assert calc["depreciation_percent"] == 0.0
    assert calc["years_in_use"] == 0.0


def test_calculate_one_year_wear():
    one_year_ago = (date.today() - timedelta(days=365)).isoformat()
    calc = calculate_depreciation(10000.0, one_year_ago, 25.0)
    assert calc["depreciation_percent"] == pytest.approx(25.0, abs=0.5)
    assert calc["residual_value"] == pytest.approx(7500.0, abs=50.0)


def test_calculate_full_wear_capped():
    old_date = (date.today() - timedelta(days=365 * 10)).isoformat()
    calc = calculate_depreciation(10000.0, old_date, 25.0)
    assert calc["residual_value"] == 0.0
    assert calc["depreciation_percent"] == 100.0


def test_calculate_invalid_date():
    calc = calculate_depreciation(5000.0, "не-дата", 10.0)
    assert calc["residual_value"] == 5000.0
    assert calc["depreciation_percent"] == 0.0


def test_category_has_depreciation_rate(client, auth_token):
    resp = client.post("/api/categories", headers=auth_header(auth_token), json={
        "name": "Тестова категорія зносу",
        "description": "Тест",
        "depreciation_rate": 20.0,
    })
    assert resp.status_code == 201
    assert resp.json()["depreciation_rate"] == 20.0


def test_depreciation_overview(client, auth_token):
    dept = client.post("/api/departments", headers=auth_header(auth_token), json={
        "name": "Тестовий підрозділ зносу",
        "description": "Тест",
    }).json()
    cat = client.post("/api/categories", headers=auth_header(auth_token), json={
        "name": "Тестова категорія активу",
        "description": "Тест",
        "depreciation_rate": 10.0,
    }).json()
    asset = client.post("/api/assets", headers=auth_header(auth_token), json={
        "inventory_number": "WEAR-001",
        "name": "Тестовий актив зносу",
        "category_id": cat["id"],
        "purchase_date": date.today().isoformat(),
        "purchase_cost": 20000.0,
        "department_id": dept["id"],
        "status": "ACTIVE",
    }).json()

    resp = client.get("/api/assets/depreciation/overview", headers=auth_header(auth_token))
    assert resp.status_code == 200
    items = {i["id"]: i for i in resp.json()}
    assert asset["id"] in items
    assert items[asset["id"]]["residual_value"] == 20000.0
    assert items[asset["id"]]["annual_rate"] == 10.0

    resp = client.get(f"/api/assets/depreciation/{asset['id']}", headers=auth_header(auth_token))
    assert resp.status_code == 200
    assert resp.json()["inventory_number"] == "WEAR-001"


def test_statistics_has_depreciation(client, auth_token):
    resp = client.get("/api/statistics", headers=auth_header(auth_token))
    assert resp.status_code == 200
    data = resp.json()
    assert "total_residual_value" in data
    assert "depreciation_by_department" in data


def test_bracket_id_normalization(client, auth_token):
    from app.services.depreciation_service import get_asset_depreciation, normalize_asset_id

    assert normalize_asset_id("[WEAR-001]") == "WEAR-001"
    assert normalize_asset_id("  [WEAR-001]  ") == "WEAR-001"

    dept = client.post("/api/departments", headers=auth_header(auth_token), json={
        "name": "Тестовий підрозділ дужок",
        "description": "Тест",
    }).json()
    cat = client.post("/api/categories", headers=auth_header(auth_token), json={
        "name": "Тестова категорія дужок",
        "description": "Тест",
        "depreciation_rate": 10.0,
    }).json()
    client.post("/api/assets", headers=auth_header(auth_token), json={
        "inventory_number": "BR-001",
        "name": "Тестовий актив дужок",
        "category_id": cat["id"],
        "purchase_date": date.today().isoformat(),
        "purchase_cost": 10000.0,
        "department_id": dept["id"],
        "status": "ACTIVE",
    })

    db = SessionLocal()
    try:
        item = get_asset_depreciation(db, "[BR-001]")
        assert item is not None
        assert item["inventory_number"] == "BR-001"
    finally:
        db.close()
