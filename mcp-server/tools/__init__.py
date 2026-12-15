import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from database import Asset, Employee, Department, Category, AssetMovement


def normalize_asset_id(asset_id: str) -> str:
    return (asset_id or "").strip().strip("[]").strip()


def get_all_assets(db: Session) -> list[dict]:
    assets = db.query(Asset).all()
    cats = {c.id: c.name for c in db.query(Category).all()}
    depts = {d.id: d.name for d in db.query(Department).all()}
    emps = {e.id: e.full_name for e in db.query(Employee).all()}
    result = []
    for a in assets:
        result.append({
            "id": a.id,
            "inventory_number": a.inventory_number,
            "name": a.name,
            "description": a.description,
            "category": cats.get(a.category_id, "Невідома"),
            "purchase_date": a.purchase_date,
            "purchase_cost": a.purchase_cost,
            "current_value": a.current_value,
            "condition": a.condition,
            "location": a.location,
            "department": depts.get(a.department_id, "Не призначено"),
            "responsible": emps.get(a.responsible_employee_id, "Не призначено"),
            "status": a.status,
        })
    return result


def get_asset_by_id(db: Session, asset_id: str) -> dict | None:
    asset_id = normalize_asset_id(asset_id)
    a = db.query(Asset).filter(Asset.id == asset_id).first()
    if not a:
        a = db.query(Asset).filter(Asset.inventory_number == asset_id).first()
    if not a:
        return None
    cats = {c.id: c.name for c in db.query(Category).all()}
    depts = {d.id: d.name for d in db.query(Department).all()}
    emps = {e.id: e.full_name for e in db.query(Employee).all()}
    return {
        "id": a.id,
        "inventory_number": a.inventory_number,
        "name": a.name,
        "description": a.description,
        "category": cats.get(a.category_id, "Невідома"),
        "purchase_date": a.purchase_date,
        "purchase_cost": a.purchase_cost,
        "current_value": a.current_value,
        "condition": a.condition,
        "location": a.location,
        "department": depts.get(a.department_id, "Не призначено"),
        "responsible": emps.get(a.responsible_employee_id, "Не призначено"),
        "status": a.status,
    }


def search_assets(db: Session, search_term: str = "", category: str = "", department: str = "", status: str = "", condition: str = "") -> list[dict]:
    query = db.query(Asset)
    if search_term:
        pattern = f"%{search_term}%"
        query = query.filter(
            (Asset.name.ilike(pattern)) | (Asset.inventory_number.ilike(pattern)) | (Asset.description.ilike(pattern)) | (Asset.location.ilike(pattern))
        )
    if category:
        cats = db.query(Category).filter(Category.name.ilike(f"%{category}%")).all()
        cat_ids = [c.id for c in cats]
        if cat_ids:
            query = query.filter(Asset.category_id.in_(cat_ids))
    if department:
        depts = db.query(Department).filter(Department.name.ilike(f"%{department}%")).all()
        dept_ids = [d.id for d in depts]
        if dept_ids:
            query = query.filter(Asset.department_id.in_(dept_ids))
    if status:
        query = query.filter(Asset.status == status)
    if condition:
        query = query.filter(Asset.condition == condition)
    return get_all_assets_from_query(db, query)


def sort_assets(db: Session, field: str = "name", order: str = "asc") -> list[dict]:
    valid_fields = ["name", "purchase_cost", "purchase_date", "inventory_number", "condition", "status"]
    if field not in valid_fields:
        field = "name"
    col = getattr(Asset, field)
    query = db.query(Asset).order_by(col.desc() if order == "desc" else col.asc())
    return get_all_assets_from_query(db, query)


def get_all_assets_from_query(db: Session, query) -> list[dict]:
    cats = {c.id: c.name for c in db.query(Category).all()}
    depts = {d.id: d.name for d in db.query(Department).all()}
    emps = {e.id: e.full_name for e in db.query(Employee).all()}
    result = []
    for a in query.all():
        result.append({
            "id": a.id,
            "inventory_number": a.inventory_number,
            "name": a.name,
            "category": cats.get(a.category_id, "Невідома"),
            "purchase_cost": a.purchase_cost,
            "condition": a.condition,
            "location": a.location,
            "department": depts.get(a.department_id, "Не призначено"),
            "responsible": emps.get(a.responsible_employee_id, "Не призначено"),
            "status": a.status,
        })
    return result


def get_all_employees(db: Session) -> list[dict]:
    employees = db.query(Employee).all()
    depts = {d.id: d.name for d in db.query(Department).all()}
    return [
        {
            "id": e.id,
            "full_name": e.full_name,
            "position": e.position,
            "department": depts.get(e.department_id, "Невідомий"),
            "phone": e.phone,
            "email": e.email,
            "status": e.employment_status,
        }
        for e in employees
    ]


def search_employees(db: Session, search_term: str = "", department: str = "") -> list[dict]:
    query = db.query(Employee)
    if search_term:
        pattern = f"%{search_term}%"
        query = query.filter((Employee.full_name.ilike(pattern)) | (Employee.position.ilike(pattern)))
    if department:
        depts = db.query(Department).filter(Department.name.ilike(f"%{department}%")).all()
        dept_ids = [d.id for d in depts]
        if dept_ids:
            query = query.filter(Employee.department_id.in_(dept_ids))
    depts = {d.id: d.name for d in db.query(Department).all()}
    return [
        {
            "id": e.id,
            "full_name": e.full_name,
            "position": e.position,
            "department": depts.get(e.department_id, "Невідомий"),
            "phone": e.phone,
            "email": e.email,
        }
        for e in query.all()
    ]


def get_all_departments(db: Session) -> list[dict]:
    return [{"id": d.id, "name": d.name, "description": d.description} for d in db.query(Department).all()]


def get_asset_movements(db: Session, asset_id: str = "") -> list[dict]:
    query = db.query(AssetMovement)
    if asset_id:
        query = query.filter(AssetMovement.asset_id == asset_id)
    movements = query.order_by(AssetMovement.movement_date.desc()).all()
    assets = {a.id: a.name for a in db.query(Asset).all()}
    return [
        {
            "id": m.id,
            "asset": assets.get(m.asset_id, m.asset_id),
            "from": m.from_location,
            "to": m.to_location,
            "date": m.movement_date,
            "reason": m.reason,
        }
        for m in movements
    ]


def get_statistics(db: Session) -> dict:
    all_assets = db.query(Asset).all()
    total = len(all_assets)
    total_value = sum(a.purchase_cost for a in all_assets)
    active = sum(1 for a in all_assets if a.status == "ACTIVE")
    in_repair = sum(1 for a in all_assets if a.status == "IN_REPAIR")
    written_off = sum(1 for a in all_assets if a.status == "WRITTEN_OFF")

    cats = {c.id: c.name for c in db.query(Category).all()}
    depts = {d.id: d.name for d in db.query(Department).all()}

    by_category = {}
    for a in all_assets:
        cat_name = cats.get(a.category_id, "Невідома")
        by_category[cat_name] = by_category.get(cat_name, 0) + 1

    by_department = {}
    for a in all_assets:
        dept_name = depts.get(a.department_id, "Не призначено")
        by_department[dept_name] = by_department.get(dept_name, 0) + 1

    by_condition = {}
    for a in all_assets:
        by_condition[a.condition] = by_condition.get(a.condition, 0) + 1

    return {
        "total_assets": total,
        "total_value": round(total_value, 2),
        "active_assets": active,
        "in_repair_assets": in_repair,
        "written_off_assets": written_off,
        "by_category": by_category,
        "by_department": by_department,
        "by_condition": by_condition,
    }


DAYS_PER_YEAR = 365.25

DEFAULT_DEPRECIATION_RATES = {
    "Комп'ютерна техніка": 25.0,
    "Офісні меблі": 10.0,
    "Транспорт": 15.0,
    "Побутова техніка": 20.0,
    "Обладнання": 12.5,
    "Інше": 10.0,
}

DEFAULT_DEPRECIATION_RATE = 10.0


def calculate_asset_depreciation(purchase_cost: float, purchase_date: str, annual_rate: float) -> dict:
    from datetime import date
    cost = purchase_cost or 0.0
    try:
        bought = date.fromisoformat(purchase_date)
        years = max((date.today() - bought).days, 0) / DAYS_PER_YEAR
    except (ValueError, TypeError):
        years = 0.0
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


def get_depreciation_report(db: Session, category: str = "", department: str = "", asset_id: str = "") -> list[dict]:
    asset_id = normalize_asset_id(asset_id)
    categories = db.query(Category).all()
    rates = {}
    names = {}
    for c in categories:
        rate = getattr(c, "depreciation_rate", None)
        if rate is None:
            rate = DEFAULT_DEPRECIATION_RATES.get(c.name, DEFAULT_DEPRECIATION_RATE)
        rates[c.id] = rate
        names[c.id] = c.name
    depts = {d.id: d.name for d in db.query(Department).all()}

    wanted_cat_ids = None
    if category:
        wanted_cat_ids = [c.id for c in categories if category.lower() in c.name.lower()]
    wanted_dept_ids = None
    if department:
        wanted_dept_ids = [d.id for d in db.query(Department).all() if department.lower() in d.name.lower()]

    query = db.query(Asset).filter(~Asset.status.in_(["WRITTEN_OFF", "LOST"]))
    if asset_id:
        query = query.filter((Asset.id == asset_id) | (Asset.inventory_number == asset_id))
    if wanted_cat_ids is not None:
        query = query.filter(Asset.category_id.in_(wanted_cat_ids))
    if wanted_dept_ids is not None:
        query = query.filter(Asset.department_id.in_(wanted_dept_ids))

    result = []
    for a in query.all():
        calc = calculate_asset_depreciation(a.purchase_cost, a.purchase_date, rates.get(a.category_id, DEFAULT_DEPRECIATION_RATE))
        result.append({
            "id": a.id,
            "inventory_number": a.inventory_number,
            "name": a.name,
            "category": names.get(a.category_id, "Невідома"),
            "department": depts.get(a.department_id, "Не призначено"),
            "purchase_cost": a.purchase_cost,
            "purchase_date": a.purchase_date,
            **calc,
        })
    result.sort(key=lambda x: x["depreciation_percent"], reverse=True)
    return result
