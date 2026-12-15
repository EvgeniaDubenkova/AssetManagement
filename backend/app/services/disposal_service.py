from typing import List, Optional

from sqlalchemy.orm import Session

from ..models.disposal import Disposal
from ..models.asset import Asset, AssetStatus
import uuid


def get_disposals(db: Session) -> List[Disposal]:
    return db.query(Disposal).order_by(Disposal.disposal_date.desc()).all()


def create_disposal(
    db: Session,
    asset_id: str,
    disposal_date: str,
    reason: str,
    responsible_employee_id: Optional[str] = None,
    asset_value_at_disposal: Optional[float] = None,
    notes: str = "",
) -> Disposal:
    disposal = Disposal(
        id=str(uuid.uuid4())[:8],
        asset_id=asset_id,
        disposal_date=disposal_date,
        reason=reason,
        responsible_employee_id=responsible_employee_id,
        asset_value_at_disposal=asset_value_at_disposal,
        notes=notes,
    )
    db.add(disposal)
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if asset:
        asset.status = AssetStatus.WRITTEN_OFF
    db.commit()
    db.refresh(disposal)
    return disposal
