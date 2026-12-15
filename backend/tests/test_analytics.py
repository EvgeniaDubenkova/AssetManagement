import os
import sys
from datetime import date, timedelta

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "test_analytics.db"
)

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database.session import Base, SessionLocal, engine
from app.models.asset import Asset, AssetCondition, AssetStatus
from app.models.category import Category
from app.models.department import Department
from app.services.analytics_service import (
    add_months,
    depreciation_schedule,
    descriptive_stats,
    forecast_residual,
    gini_coefficient,
    herfindahl_index,
    linear_regression,
    pareto_analysis,
    entropy_topsis,
)
from app.services.auth_service import create_admin_if_needed


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    create_admin_if_needed(db, "admin123")
    db.add_all([
        Department(id="dep-test-1", name="Аналітичний відділ", description="Тест"),
        Category(id="cat-test-1", name="Комп'ютерна техніка", description="Тест", depreciation_rate=25.0),
        Category(id="cat-test-2", name="Офісні меблі", description="Тест", depreciation_rate=10.0),
    ])
    db.add(Asset(
        id="asset-test-1",
        inventory_number="AN-001",
        name="Тестовий ноутбук",
        category_id="cat-test-1",
        purchase_date=(date.today() - timedelta(days=730)).isoformat(),
        purchase_cost=100000.0,
        current_value=50000.0,
        condition=AssetCondition.GOOD,
        department_id="dep-test-1",
        status=AssetStatus.ACTIVE,
    ))
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_token(client):
    response = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    return response.json()["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_add_months_handles_leap_year():
    assert add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)
    assert add_months(date(2025, 12, 15), 2) == date(2026, 2, 15)


def test_descriptive_stats():
    stats = descriptive_stats([10, 20, 30, 40, 50])
    assert stats["mean"] == 30.0
    assert stats["median"] == 30.0
    assert stats["std_dev"] == pytest.approx(15.81, abs=0.01)
    assert stats["cv"] == pytest.approx(52.7, abs=0.1)
    assert stats["skewness"] == pytest.approx(0.0, abs=1e-6)
    assert stats["ci95_lower"] < stats["mean"] < stats["ci95_upper"]


def test_gini_and_hhi():
    assert gini_coefficient([10, 10, 10, 10]) == pytest.approx(0.0, abs=1e-9)
    assert gini_coefficient([0, 0, 0, 10]) == pytest.approx(0.75, abs=1e-9)
    assert herfindahl_index([1, 1, 1, 1]) == pytest.approx(2500.0)
    assert herfindahl_index([1, 0, 0, 0]) == pytest.approx(10000.0)


def test_pareto_analysis():
    result = pareto_analysis([("a", 80), ("b", 10), ("c", 10)], threshold=0.8)
    assert result["assets_count"] == 1
    assert result["value_percent"] == 80.0
    assert result["top"][0]["label"] == "a"


def test_entropy_topsis_ranks_better_asset_first():
    items = [
        {"id": "bad", "name": "Старий", "wear": 90, "age": 8, "condition_score": 10, "residual_ratio": 0.05},
        {"id": "good", "name": "Новий", "wear": 5, "age": 1, "condition_score": 100, "residual_ratio": 0.95},
    ]
    result = entropy_topsis(items)
    assert len(result["ranking"]) == 2
    assert result["ranking"][0]["id"] == "good"
    assert result["ranking"][0]["score"] > result["ranking"][1]["score"]
    assert sum(c["weight"] for c in result["criteria"]) == pytest.approx(1.0, abs=1e-3)


def test_depreciation_models_ordering_and_salvage():
    purchase = (date.today() - timedelta(days=730)).isoformat()
    linear = depreciation_schedule(100000, purchase, "linear", 25.0, 0.05)
    declining = depreciation_schedule(100000, purchase, "declining", 25.0, 0.05, 2.0)
    syd = depreciation_schedule(100000, purchase, "syd", 25.0, 0.05)
    assert declining["residual_value"] < syd["residual_value"] < linear["residual_value"]
    for result in (linear, declining, syd):
        assert result["residual_value"] >= result["salvage_value"] - 0.01
        assert result["schedule"][0]["year"] == 0
        assert result["schedule"][-1]["closing_value"] >= result["salvage_value"] - 0.01


def test_linear_regression_exact_line():
    model = linear_regression([0, 1, 2, 3, 4], [5, 7, 9, 11, 13])
    assert model["slope"] == pytest.approx(2.0)
    assert model["intercept"] == pytest.approx(5.0)
    assert model["r_squared"] == pytest.approx(1.0)


def test_forecast_residual_intervals():
    items = [{
        "purchase_cost": 50000.0,
        "purchase_date": (date.today() - timedelta(days=365)).isoformat(),
        "annual_rate": 20.0,
    }]
    result = forecast_residual(items, months=12, method="linear")
    assert len(result["series"]) == 13
    assert result["trend"]["r_squared"] > 0.9
    assert result["forecast"]["lower_95"] <= result["forecast"]["residual_value"] <= result["forecast"]["upper_95"]


def test_api_analytics_endpoints(client, auth_token):
    overview = client.get("/api/analytics/overview", headers=auth_header(auth_token))
    assert overview.status_code == 200
    data = overview.json()
    assert data["descriptive"]["count"] >= 1
    assert "gini" in data and "hhi_by_department" in data

    ranking = client.get("/api/analytics/ranking?limit=5", headers=auth_header(auth_token))
    assert ranking.status_code == 200
    assert ranking.json()["ranking"][0]["rank"] == 1

    forecast = client.get("/api/analytics/forecast?months=6&method=syd", headers=auth_header(auth_token))
    assert forecast.status_code == 200
    assert forecast.json()["months"] == 6

    methods = client.get("/api/assets/depreciation/methods", headers=auth_header(auth_token))
    assert methods.status_code == 200
    assert {m["key"] for m in methods.json()} == {"linear", "declining", "syd"}

    schedule = client.get("/api/assets/depreciation/schedule/AN-001?method=declining", headers=auth_header(auth_token))
    assert schedule.status_code == 200
    assert schedule.json()["method"] == "declining"

    comparison = client.get("/api/assets/depreciation/compare/AN-001", headers=auth_header(auth_token))
    assert comparison.status_code == 200
    assert len(comparison.json()) == 3
