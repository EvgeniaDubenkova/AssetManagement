from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..schemas.asset import AssetCreate, AssetUpdate, AssetResponse
from ..services.asset_service import get_assets, get_asset_by_id, create_asset, update_asset, delete_asset

router = APIRouter(prefix="/assets", tags=["assets"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[AssetResponse])
def list_assets(
    category_id: Optional[str] = Query(None),
    department_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    condition: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: Optional[str] = Query(None),
    sort_order: str = Query("asc"),
    db: Session = Depends(get_db),
):
    return get_assets(db, category_id, department_id, status, condition, search, sort_by, sort_order)


@router.post("", response_model=AssetResponse, status_code=201)
def create_new_asset(req: AssetCreate, db: Session = Depends(get_db)):
    return create_asset(db, **req.model_dump())


@router.get("/{asset_id}", response_model=AssetResponse)
def read_asset(asset_id: str, db: Session = Depends(get_db)):
    asset = get_asset_by_id(db, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Майно не знайдено")
    return asset


@router.put("/{asset_id}", response_model=AssetResponse)
def update_existing_asset(asset_id: str, req: AssetUpdate, db: Session = Depends(get_db)):
    asset = update_asset(db, asset_id, **req.model_dump(exclude_unset=True))
    if not asset:
        raise HTTPException(status_code=404, detail="Майно не знайдено")
    return asset


@router.delete("/{asset_id}")
def delete_existing_asset(asset_id: str, db: Session = Depends(get_db)):
    if not delete_asset(db, asset_id):
        raise HTTPException(status_code=404, detail="Майно не знайдено")
    return {"detail": "Майно видалено"}
