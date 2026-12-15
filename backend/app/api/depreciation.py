from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..models.asset import Asset
from ..schemas.analytics import (
    DepreciationMethodResponse,
    DepreciationScheduleResponse,
)
from ..schemas.depreciation import AssetDepreciationResponse
from ..services.analytics_service import (
    DEPRECIATION_METHODS,
    depreciation_schedule,
)
from ..services.depreciation_service import (
    get_asset_depreciation,
    get_category_rates,
    get_depreciation_overview,
    normalize_asset_id,
)

router = APIRouter(prefix="/assets/depreciation", tags=["depreciation"], dependencies=[Depends(get_current_user)])


@router.get("/methods", response_model=list[DepreciationMethodResponse])
def depreciation_methods():
    """Доступні математичні моделі нарахування зносу."""
    return [
        DepreciationMethodResponse(key=key, **info)
        for key, info in DEPRECIATION_METHODS.items()
    ]


@router.get("/overview", response_model=list[AssetDepreciationResponse])
def depreciation_overview(db: Session = Depends(get_db)):
    return get_depreciation_overview(db)


@router.get("/schedule/{asset_id}", response_model=DepreciationScheduleResponse)
def depreciation_schedule_for_asset(
    asset_id: str,
    method: str = Query("linear", pattern="^(linear|declining|syd)$"),
    salvage_rate: float = Query(0.05, ge=0, le=0.95),
    factor: float = Query(2.0, ge=1, le=3),
    db: Session = Depends(get_db),
):
    """Річний графік списання вартості за однією з математичних моделей."""
    clean_id = normalize_asset_id(asset_id)
    asset = db.query(Asset).filter(Asset.id == clean_id).first()
    if not asset:
        asset = db.query(Asset).filter(Asset.inventory_number == clean_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Майно не знайдено")
    rate = get_category_rates(db).get(asset.category_id, 10.0)
    return depreciation_schedule(
        asset.purchase_cost,
        asset.purchase_date,
        method=method,
        annual_rate=rate,
        salvage_rate=salvage_rate,
        factor=factor,
    )


@router.get("/compare/{asset_id}", response_model=list[DepreciationScheduleResponse])
def depreciation_compare(
    asset_id: str,
    salvage_rate: float = Query(0.05, ge=0, le=0.95),
    factor: float = Query(2.0, ge=1, le=3),
    db: Session = Depends(get_db),
):
    """Порівняння всіх моделей амортизації для однієї одиниці майна."""
    clean_id = normalize_asset_id(asset_id)
    asset = db.query(Asset).filter(Asset.id == clean_id).first()
    if not asset:
        asset = db.query(Asset).filter(Asset.inventory_number == clean_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Майно не знайдено")
    rate = get_category_rates(db).get(asset.category_id, 10.0)
    return [
        depreciation_schedule(
            asset.purchase_cost,
            asset.purchase_date,
            method=key,
            annual_rate=rate,
            salvage_rate=salvage_rate,
            factor=factor,
        )
        for key in DEPRECIATION_METHODS
    ]


@router.get("/{asset_id}", response_model=AssetDepreciationResponse)
def depreciation_detail(asset_id: str, db: Session = Depends(get_db)):
    item = get_asset_depreciation(db, asset_id)
    if not item:
        raise HTTPException(status_code=404, detail="Майно не знайдено")
    return item
