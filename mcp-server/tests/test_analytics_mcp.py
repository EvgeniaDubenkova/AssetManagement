import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

from tools.analytics import (
    add_months,
    depreciation_schedule,
    descriptive_stats,
    forecast,
    gini,
    hhi,
    pareto,
    topsis,
)


def test_descriptive_stats_and_indices():
    stats = descriptive_stats([10, 20, 30, 40, 50])
    assert stats["mean"] == 30
    assert stats["std_dev"] == pytest.approx(15.81, abs=0.01)
    assert gini([10, 10, 10, 10]) == pytest.approx(0.0)
    assert hhi([1, 1, 1, 1]) == pytest.approx(2500.0)
    assert pareto([("a", 80), ("b", 20)])["assets_count"] == 1


def test_schedule_models():
    purchase = (date.today() - timedelta(days=730)).isoformat()
    linear = depreciation_schedule(100000, purchase, "linear", 25.0, 0.05)
    declining = depreciation_schedule(100000, purchase, "declining", 25.0, 0.05, 2.0)
    syd = depreciation_schedule(100000, purchase, "syd", 25.0, 0.05)
    assert declining["residual_value"] < syd["residual_value"] < linear["residual_value"]
    assert linear["residual_value"] >= linear["salvage_value"] - 0.01


def test_topsis_and_forecast():
    items = [
        {"id": "a", "name": "Старий", "wear": 90, "age": 8, "condition_score": 10, "residual_ratio": 0.05},
        {"id": "b", "name": "Новий", "wear": 5, "age": 1, "condition_score": 100, "residual_ratio": 0.95},
    ]
    ranking = topsis(items)["ranking"]
    assert ranking[0]["id"] == "b"
    prediction = forecast([{
        "purchase_cost": 50000.0,
        "purchase_date": (date.today() - timedelta(days=365)).isoformat(),
        "annual_rate": 20.0,
    }], months=6)
    assert len(prediction["series"]) == 7
    assert prediction["trend"]["r_squared"] > 0.9
    assert prediction["forecast"]["lower_95"] <= prediction["forecast"]["residual_value"]


def test_add_months():
    assert add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)
