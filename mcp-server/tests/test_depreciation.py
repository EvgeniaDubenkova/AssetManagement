import sys
import os
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, Asset, Category, Department, Employee
from tools import calculate_asset_depreciation, get_depreciation_report


@pytest.fixture(scope="module")
def db():
    mem_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=mem_engine)
    Session = sessionmaker(bind=mem_engine)
    session = Session()

    session.add(Department(id="d1", name="IT-відділ", description="Тест"))
    session.add(Category(id="c1", name="Комп'ютерна техніка", description="Тест", depreciation_rate=25.0))
    session.add(Category(id="c2", name="Офісні меблі", description="Тест"))

    old_date = (date.today() - timedelta(days=730)).isoformat()
    session.add(Asset(
        id="a1", inventory_number="W-001", name="Старий ноутбук",
        category_id="c1", purchase_date=old_date, purchase_cost=20000.0,
        department_id="d1", status="ACTIVE",
    ))
    session.add(Asset(
        id="a2", inventory_number="W-002", name="Новий стіл",
        category_id="c2", purchase_date=date.today().isoformat(), purchase_cost=5000.0,
        department_id="d1", status="ACTIVE",
    ))
    session.commit()
    yield session
    session.close()


def test_calc_new_asset():
    calc = calculate_asset_depreciation(5000.0, date.today().isoformat(), 10.0)
    assert calc["residual_value"] == 5000.0
    assert calc["depreciation_percent"] == 0.0


def test_calc_two_year_wear():
    old = (date.today() - timedelta(days=730)).isoformat()
    calc = calculate_asset_depreciation(20000.0, old, 25.0)
    assert calc["depreciation_percent"] == pytest.approx(50.0, abs=0.5)
    assert calc["residual_value"] == pytest.approx(10000.0, abs=100.0)


def test_report_sorted_by_wear(db):
    report = get_depreciation_report(db)
    assert len(report) == 2
    assert report[0]["inventory_number"] == "W-001"
    assert report[0]["depreciation_percent"] > report[1]["depreciation_percent"]


def test_report_filter_by_category(db):
    report = get_depreciation_report(db, category="Комп'ютерна")
    assert len(report) == 1
    assert report[0]["name"] == "Старий ноутбук"


def test_report_filter_by_department(db):
    report = get_depreciation_report(db, department="IT")
    assert len(report) == 2


def test_report_default_rate_for_missing(db):
    report = get_depreciation_report(db, asset_id="W-002")
    assert len(report) == 1
    assert report[0]["annual_rate"] == 10.0


def test_report_bracket_id(db):
    report = get_depreciation_report(db, asset_id="[W-002]")
    assert len(report) == 1
    assert report[0]["inventory_number"] == "W-002"
