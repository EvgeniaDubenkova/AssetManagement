from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..schemas.statistics import StatisticsResponse
from ..services.stats_service import get_statistics

router = APIRouter(prefix="/statistics", tags=["statistics"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=StatisticsResponse)
def get_stats(db: Session = Depends(get_db)):
    return get_statistics(db)
