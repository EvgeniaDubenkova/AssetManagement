from pydantic import BaseModel
from typing import Optional


class AssetDepreciationResponse(BaseModel):
    id: str
    inventory_number: str
    name: str
    purchase_cost: float
    purchase_date: str
    annual_rate: float
    years_in_use: float
    depreciated_amount: float
    residual_value: float
    depreciation_percent: float
    department_id: Optional[str] = None
