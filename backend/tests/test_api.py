import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_data.db")

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.session import engine, Base, SessionLocal
from app.services.auth_service import create_admin_if_needed
from app.models.category import Category
from app.models.department import Department


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    create_admin_if_needed(db, "admin123")
    db.add_all([
        Department(id="api-dep-1", name="Тестовий підрозділ", description="Тест"),
        Category(id="api-cat-1", name="Тестова категорія", description="Тест", depreciation_rate=10.0),
    ])
    db.commit()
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


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_login_success(client):
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_failure(client):
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "wrong"})
    assert resp.status_code == 401


def test_register_user(client):
    resp = client.post("/api/auth/register", json={
        "username": "testuser",
        "email": "test@ua.ua",
        "full_name": "Тестовий Користувач",
        "password": "test123",
    })
    assert resp.status_code == 201
    assert resp.json()["username"] == "testuser"


def test_get_assets(client, auth_token):
    resp = client.get("/api/assets", headers=auth_header(auth_token))
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_create_asset(client, auth_token):
    categories = client.get("/api/categories", headers=auth_header(auth_token)).json()
    departments = client.get("/api/departments", headers=auth_header(auth_token)).json()
    resp = client.post("/api/assets", headers=auth_header(auth_token), json={
        "inventory_number": "TEST-001",
        "name": "Тестове майно",
        "description": "Опис тестового майна",
        "category_id": categories[0]["id"] if categories else "",
        "purchase_date": "2024-01-01",
        "purchase_cost": 10000.0,
        "current_value": 8000.0,
        "condition": "GOOD",
        "location": "Тестовий кабінет",
        "department_id": departments[0]["id"] if departments else "",
        "status": "ACTIVE",
    })
    assert resp.status_code == 201
    assert resp.json()["inventory_number"] == "TEST-001"


def test_search_assets(client, auth_token):
    resp = client.get("/api/assets?search=тестове", headers=auth_header(auth_token))
    assert resp.status_code == 200


def test_sort_assets(client, auth_token):
    resp = client.get("/api/assets?sort_by=purchase_cost&sort_order=desc", headers=auth_header(auth_token))
    assert resp.status_code == 200


def test_get_departments(client, auth_token):
    resp = client.get("/api/departments", headers=auth_header(auth_token))
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_get_categories(client, auth_token):
    resp = client.get("/api/categories", headers=auth_header(auth_token))
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_get_employees(client, auth_token):
    resp = client.get("/api/employees", headers=auth_header(auth_token))
    assert resp.status_code == 200


def test_get_statistics(client, auth_token):
    resp = client.get("/api/statistics", headers=auth_header(auth_token))
    assert resp.status_code == 200
    data = resp.json()
    assert "total_assets" in data
    assert "total_value" in data
    assert "assets_by_category" in data


def test_get_movements(client, auth_token):
    resp = client.get("/api/movements", headers=auth_header(auth_token))
    assert resp.status_code == 200


def test_get_disposals(client, auth_token):
    resp = client.get("/api/disposals", headers=auth_header(auth_token))
    assert resp.status_code == 200
