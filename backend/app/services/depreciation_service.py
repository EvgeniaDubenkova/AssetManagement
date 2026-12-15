from datetime import date
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from ..models.asset import Asset, AssetStatus
from ..models.category import Category
from ..models.department import Department

__all__ = [
    "DEFAULT_RATES",
    "DEFAULT_RATE",
    "calculate_depreciation",
    "get_depreciation_overview",
    "get_asset_depreciation",
    "get_depreciation_by_department",
    "apply_default_rates",
]

DAYS_PER_YEAR = 365.25

DEFAULT_RATES: Dict[str, float] = {
    "Комп'ютерна техніка": 25.0,
    "Офісні меблі": 10.0,
    "Транспорт": 15.0,
    "Побутова техніка": 20.0,
    "Обладнання": 12.5,
    "Інше": 10.0,
}

DEFAULT_RATE = 10.0


def years_in_use(purchase_date: str) -> float:
    try:
        bought = date.fromisoformat(purchase_date)
    except (ValueError, TypeError):
        return 0.0
    return max((date.today() - bought).days, 0) / DAYS_PER_YEAR


def calculate_depreciation(purchase_cost: float, purchase_date: str, annual_rate: float) -> dict:
    cost = purchase_cost or 0.0
    years = years_in_use(purchase_date)
    rate = max(annual_rate or 0.0, 0.0)
    if cost <= 0:
        return {
            "annual_rate": rate,
            "years_in_use": round(years, 2),
            "depreciated_amount": 0.0,
            "residual_value": 0.0,
            "depreciation_percent": 0.0,
        }
    depreciated = min(cost * (rate / 100.0) * years, cost)
    residual = cost - depreciated
    return {
        "annual_rate": rate,
        "years_in_use": round(years, 2),
        "depreciated_amount": round(depreciated, 2),
        "residual_value": round(residual, 2),
        "depreciation_percent": round(depreciated / cost * 100.0, 2),
    }


def get_category_rates(db: Session) -> Dict[str, float]:
    rates: Dict[str, float] = {}
    for c in db.query(Category).all():
        rate = getattr(c, "depreciation_rate", None)
        if rate is None:
            rate = DEFAULT_RATES.get(c.name, DEFAULT_RATE)
        rates[c.id] = rate
    return rates


def get_depreciation_overview(db: Session) -> List[dict]:
    assets = (
        db.query(Asset)
        .filter(~Asset.status.in_([AssetStatus.WRITTEN_OFF, AssetStatus.LOST]))
        .order_by(Asset.inventory_number)
        .all()
    )
    rates = get_category_rates(db)
    result = []
    for a in assets:
        calc = calculate_depreciation(a.purchase_cost, a.purchase_date, rates.get(a.category_id, DEFAULT_RATE))
        result.append({
            "id": a.id,
            "inventory_number": a.inventory_number,
            "name": a.name,
            "purchase_cost": a.purchase_cost,
            "purchase_date": a.purchase_date,
            "department_id": a.department_id,
            **calc,
        })
    return result


def normalize_asset_id(asset_id: str) -> str:
    return (asset_id or "").strip().strip("[]").strip()


def get_asset_depreciation(db: Session, asset_id: str) -> Optional[dict]:
    asset_id = normalize_asset_id(asset_id)
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        asset = db.query(Asset).filter(Asset.inventory_number == asset_id).first()
    if not asset:
        return None
    rates = get_category_rates(db)
    calc = calculate_depreciation(asset.purchase_cost, asset.purchase_date, rates.get(asset.category_id, DEFAULT_RATE))
    return {
        "id": asset.id,
        "inventory_number": asset.inventory_number,
        "name": asset.name,
        "purchase_cost": asset.purchase_cost,
        "purchase_date": asset.purchase_date,
        "department_id": asset.department_id,
        **calc,
    }


def get_depreciation_by_department(db: Session) -> Dict[str, dict]:
    departments = {d.id: d.name for d in db.query(Department).all()}
    totals: Dict[str, dict] = {}
    for item in get_depreciation_overview(db):
        dept_name = departments.get(item["department_id"], "Не призначено")
        entry = totals.setdefault(dept_name, {"depreciated_amount": 0.0, "residual_value": 0.0})
        entry["depreciated_amount"] += item["depreciated_amount"]
        entry["residual_value"] += item["residual_value"]
    for entry in totals.values():
        entry["depreciated_amount"] = round(entry["depreciated_amount"], 2)
        entry["residual_value"] = round(entry["residual_value"], 2)
    return totals


def apply_default_rates(db: Session):
    for category in db.query(Category).all():
        if getattr(category, "depreciation_rate", None) is None:
            category.depreciation_rate = DEFAULT_RATES.get(category.name, DEFAULT_RATE)
    db.commit()
