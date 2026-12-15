import uuid
from typing import Optional, List

from sqlalchemy.orm import Session

from ..models.asset import Asset


def get_assets(
    db: Session,
    category_id: Optional[str] = None,
    department_id: Optional[str] = None,
    status: Optional[str] = None,
    condition: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: str = "asc",
) -> List[Asset]:
    query = db.query(Asset)
    if category_id:
        query = query.filter(Asset.category_id == category_id)
    if department_id:
        query = query.filter(Asset.department_id == department_id)
    if status:
        query = query.filter(Asset.status == status)
    if condition:
        query = query.filter(Asset.condition == condition)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Asset.name.ilike(search_pattern))
            | (Asset.inventory_number.ilike(search_pattern))
            | (Asset.description.ilike(search_pattern))
            | (Asset.location.ilike(search_pattern))
        )
    if sort_by and hasattr(Asset, sort_by):
        col = getattr(Asset, sort_by)
        query = query.order_by(col.desc() if sort_order == "desc" else col.asc())
    return query.all()


def get_asset_by_id(db: Session, asset_id: str) -> Optional[Asset]:
    asset_id = (asset_id or "").strip().strip("[]").strip()
    return db.query(Asset).filter(Asset.id == asset_id).first()


def get_asset_by_inventory(db: Session, inventory_number: str) -> Optional[Asset]:
    return db.query(Asset).filter(Asset.inventory_number == inventory_number).first()


def create_asset(db: Session, **kwargs) -> Asset:
    asset_id = str(uuid.uuid4())[:8]
    asset = Asset(id=asset_id, **kwargs)
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


def update_asset(db: Session, asset_id: str, **kwargs) -> Optional[Asset]:
    asset = get_asset_by_id(db, asset_id)
    if not asset:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(asset, key):
            setattr(asset, key, value)
    db.commit()
    db.refresh(asset)
    return asset


def delete_asset(db: Session, asset_id: str) -> bool:
    asset = get_asset_by_id(db, asset_id)
    if not asset:
        return False
    db.delete(asset)
    db.commit()
    return True
