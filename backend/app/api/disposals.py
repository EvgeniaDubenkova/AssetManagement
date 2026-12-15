from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..schemas.disposal import DisposalCreate, DisposalResponse
from ..services.disposal_service import get_disposals, create_disposal

router = APIRouter(prefix="/disposals", tags=["disposals"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[DisposalResponse])
def list_disposals(db: Session = Depends(get_db)):
    return get_disposals(db)


@router.post("", response_model=DisposalResponse, status_code=201)
def create_new_disposal(req: DisposalCreate, db: Session = Depends(get_db)):
    return create_disposal(
        db,
        req.asset_id,
        req.disposal_date,
        req.reason,
        req.responsible_employee_id,
        req.asset_value_at_disposal,
        req.notes,
    )
