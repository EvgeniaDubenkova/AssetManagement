from sqlalchemy.orm import Session

from ..models.asset import Asset, AssetStatus
from ..models.category import Category
from ..models.department import Department
from ..models.employee import Employee
from .depreciation_service import get_depreciation_by_department


def get_statistics(db: Session) -> dict:
    total_assets = db.query(Asset).count()
    all_assets = db.query(Asset).all()

    total_value = sum(a.purchase_cost for a in all_assets)
    active_assets = db.query(Asset).filter(Asset.status == AssetStatus.ACTIVE).count()
    in_repair_assets = db.query(Asset).filter(Asset.status == AssetStatus.IN_REPAIR).count()
    written_off_assets = db.query(Asset).filter(Asset.status == AssetStatus.WRITTEN_OFF).count()

    categories = {c.id: c.name for c in db.query(Category).all()}
    departments = {d.id: d.name for d in db.query(Department).all()}

    assets_by_category = {}
    for a in all_assets:
        cat_name = categories.get(a.category_id, "Невідома")
        assets_by_category[cat_name] = assets_by_category.get(cat_name, 0) + 1

    assets_by_department = {}
    for a in all_assets:
        dept_name = departments.get(a.department_id, "Не призначено")
        assets_by_department[dept_name] = assets_by_department.get(dept_name, 0) + 1

    assets_by_condition = {}
    for a in all_assets:
        cond = a.condition.value if hasattr(a.condition, "value") else str(a.condition)
        assets_by_condition[cond] = assets_by_condition.get(cond, 0) + 1

    depreciation_by_department = get_depreciation_by_department(db)
    total_residual_value = round(
        sum(entry["residual_value"] for entry in depreciation_by_department.values()), 2
    )

    return {
        "total_assets": total_assets,
        "total_value": round(total_value, 2),
        "active_assets": active_assets,
        "in_repair_assets": in_repair_assets,
        "written_off_assets": written_off_assets,
        "assets_by_category": assets_by_category,
        "assets_by_department": assets_by_department,
        "assets_by_condition": assets_by_condition,
        "total_residual_value": total_residual_value,
        "depreciation_by_department": depreciation_by_department,
    }
