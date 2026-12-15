from pydantic import BaseModel
from typing import Optional


class MovementCreate(BaseModel):
    asset_id: str
    from_location: str
    to_location: str
    from_department_id: Optional[str] = None
    to_department_id: Optional[str] = None
    responsible_employee_id: Optional[str] = None
    movement_date: str
    reason: str = ""


class MovementResponse(BaseModel):
    id: str
    asset_id: str
    from_location: str
    to_location: str
    from_department_id: Optional[str]
    to_department_id: Optional[str]
    responsible_employee_id: Optional[str]
    movement_date: str
    reason: str

    class Config:
        from_attributes = True
