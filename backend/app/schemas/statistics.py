from pydantic import BaseModel
from typing import Optional


class StatisticsResponse(BaseModel):
    total_assets: int
    total_value: float
    active_assets: int
    in_repair_assets: int
    written_off_assets: int
    assets_by_category: dict
    assets_by_department: dict
    assets_by_condition: dict
    total_residual_value: float = 0.0
    depreciation_by_department: dict = {}
