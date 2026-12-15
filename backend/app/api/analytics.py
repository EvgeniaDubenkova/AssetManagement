from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..schemas.analytics import AnalyticsOverviewResponse, ForecastResponse, TopsisResponse
from ..services.analytics_service import get_analytics_overview, get_forecast, get_topsis_ranking

router = APIRouter(prefix="/analytics", tags=["analytics"], dependencies=[Depends(get_current_user)])


@router.get("/overview", response_model=AnalyticsOverviewResponse)
def analytics_overview(db: Session = Depends(get_db)):
    """Описова статистика, індекси Джині/HHI та аналіз Парето за вартістю майна."""
    return get_analytics_overview(db)


@router.get("/ranking", response_model=TopsisResponse)
def analytics_ranking(
    limit: int = Query(0, ge=0, le=200),
    db: Session = Depends(get_db),
):
    """Багатокритеріальний рейтинг майна методом TOPSIS з ентропійними вагами."""
    return get_topsis_ranking(db, limit=limit)


@router.get("/forecast", response_model=ForecastResponse)
def analytics_forecast(
    months: int = Query(12, ge=1, le=60),
    method: str = Query("linear", pattern="^(linear|declining|syd)$"),
    db: Session = Depends(get_db),
):
    """Прогноз залишкової вартості на основі лінійної регресії та обраної моделі зносу."""
    return get_forecast(db, months=months, method=method)
