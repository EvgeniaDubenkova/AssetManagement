from pydantic import BaseModel
from typing import Optional


class DisposalCreate(BaseModel):
    asset_id: str
    disposal_date: str
    reason: str
    responsible_employee_id: Optional[str] = None
    asset_value_at_disposal: Optional[float] = None
    notes: str = ""


class DisposalResponse(BaseModel):
    id: str
    asset_id: str
    disposal_date: str
    reason: str
    responsible_employee_id: Optional[str]
    asset_value_at_disposal: Optional[float]
    notes: str

    class Config:
        from_attributes = True
