from typing import List, Optional

from sqlalchemy.orm import Session

from ..models.asset import Asset
from ..models.asset_movement import AssetMovement
import uuid


def get_movements(db: Session, asset_id: Optional[str] = None) -> List[AssetMovement]:
    query = db.query(AssetMovement)
    if asset_id:
        query = query.filter(AssetMovement.asset_id == asset_id)
    return query.order_by(AssetMovement.movement_date.desc()).all()


def get_movement_by_id(db: Session, mov_id: str) -> Optional[AssetMovement]:
    return db.query(AssetMovement).filter(AssetMovement.id == mov_id).first()


def create_movement(
    db: Session,
    asset_id: str,
    from_location: str,
    to_location: str,
    from_department_id: Optional[str],
    to_department_id: Optional[str],
    responsible_employee_id: Optional[str],
    movement_date: str,
    reason: str = "",
) -> AssetMovement:
    mov = AssetMovement(
        id=str(uuid.uuid4())[:8],
        asset_id=asset_id,
        from_location=from_location,
        to_location=to_location,
        from_department_id=from_department_id,
        to_department_id=to_department_id,
        responsible_employee_id=responsible_employee_id,
        movement_date=movement_date,
        reason=reason,
    )
    db.add(mov)
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if asset:
        asset.location = to_location
        if to_department_id:
            asset.department_id = to_department_id
        if responsible_employee_id:
            asset.responsible_employee_id = responsible_employee_id
    db.commit()
    db.refresh(mov)
    return mov
