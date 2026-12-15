import sys
import os
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, Asset, Category, Department, Employee
from tools import (
    get_all_assets,
    get_asset_by_id,
    search_assets,
    sort_assets,
    get_statistics,
    get_all_employees,
    get_all_departments,
)


@pytest.fixture(scope="module")
def db():
    mem_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=mem_engine)
    Session = sessionmaker(bind=mem_engine)
    session = Session()

    did = str(uuid.uuid4())[:8]
    session.add(Department(id=did, name="IT-відділ", description="Тестовий підрозділ"))

    cid = str(uuid.uuid4())[:8]
    session.add(Category(id=cid, name="Комп'ютерна техніка", description="Тестова категорія"))

    eid = str(uuid.uuid4())[:8]
    session.add(Employee(id=eid, full_name="Тестовий Працівник", position="Інженер", department_id=did))

    aid = str(uuid.uuid4())[:8]
    session.add(Asset(
        id=aid, inventory_number="T-001", name="Тестовий ноутбук",
        category_id=cid, purchase_date="2024-01-01", purchase_cost=25000,
        current_value=20000, condition="GOOD", location="Кабінет 1",
        department_id=did, responsible_employee_id=eid, status="ACTIVE",
    ))

    aid2 = str(uuid.uuid4())[:8]
    session.add(Asset(
        id=aid2, inventory_number="T-002", name="Тестовий стіл",
        category_id=cid, purchase_date="2024-02-01", purchase_cost=5000,
        current_value=4000, condition="NEW", location="Кабінет 2",
        department_id=did, responsible_employee_id=eid, status="ACTIVE",
    ))

    session.commit()
    yield session
    session.close()


def test_get_all_assets(db):
    assets = get_all_assets(db)
    assert len(assets) == 2
    assert assets[0]["name"] in ["Тестовий ноутбук", "Тестовий стіл"]


def test_get_asset_by_id(db):
    assets = get_all_assets(db)
    asset = get_asset_by_id(db, assets[0]["id"])
    assert asset is not None
    assert asset["name"] in ["Тестовий ноутбук", "Тестовий стіл"]


def test_get_asset_by_id_with_brackets(db):
    asset = get_asset_by_id(db, "[T-001]")
    assert asset is not None
    assert asset["name"] == "Тестовий ноутбук"


def test_search_assets(db):
    results = search_assets(db, search_term="ноутбук")
    assert len(results) == 1
    assert results[0]["name"] == "Тестовий ноутбук"


def test_search_assets_by_category(db):
    results = search_assets(db, category="Комп'ютерна техніка")
    assert len(results) == 2


def test_sort_assets_by_cost_desc(db):
    assets = sort_assets(db, field="purchase_cost", order="desc")
    assert assets[0]["purchase_cost"] >= assets[1]["purchase_cost"]


def test_sort_assets_by_cost_asc(db):
    assets = sort_assets(db, field="purchase_cost", order="asc")
    assert assets[0]["purchase_cost"] <= assets[1]["purchase_cost"]


def test_get_statistics(db):
    stats = get_statistics(db)
    assert stats["total_assets"] == 2
    assert stats["total_value"] == 30000.0
    assert stats["active_assets"] == 2


def test_get_all_employees(db):
    employees = get_all_employees(db)
    assert len(employees) == 1
    assert employees[0]["full_name"] == "Тестовий Працівник"


def test_get_all_departments(db):
    departments = get_all_departments(db)
    assert len(departments) == 1
    assert departments[0]["name"] == "IT-відділ"
