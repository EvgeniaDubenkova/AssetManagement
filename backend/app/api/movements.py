from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..schemas.movement import MovementCreate, MovementResponse
from ..services.movement_service import get_movements, create_movement

router = APIRouter(prefix="/movements", tags=["movements"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[MovementResponse])
def list_movements(asset_id: Optional[str] = Query(None), db: Session = Depends(get_db)):
    return get_movements(db, asset_id)


@router.post("", response_model=MovementResponse, status_code=201)
def create_new_movement(req: MovementCreate, db: Session = Depends(get_db)):
    return create_movement(
        db,
        req.asset_id,
        req.from_location,
        req.to_location,
        req.from_department_id,
        req.to_department_id,
        req.responsible_employee_id,
        req.movement_date,
        req.reason,
    )
