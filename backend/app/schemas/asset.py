from pydantic import BaseModel
from typing import Optional


class AssetCreate(BaseModel):
    inventory_number: str
    name: str
    description: str = ""
    category_id: str
    purchase_date: str
    purchase_cost: float
    current_value: Optional[float] = None
    condition: str = "GOOD"
    location: str = ""
    responsible_employee_id: Optional[str] = None
    department_id: Optional[str] = None
    status: str = "ACTIVE"


class AssetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[str] = None
    purchase_date: Optional[str] = None
    purchase_cost: Optional[float] = None
    current_value: Optional[float] = None
    condition: Optional[str] = None
    location: Optional[str] = None
    responsible_employee_id: Optional[str] = None
    department_id: Optional[str] = None
    status: Optional[str] = None


class AssetResponse(BaseModel):
    id: str
    inventory_number: str
    name: str
    description: str
    category_id: str
    purchase_date: str
    purchase_cost: float
    current_value: Optional[float]
    condition: str
    location: str
    responsible_employee_id: Optional[str]
    department_id: Optional[str]
    status: str

    class Config:
        from_attributes = True
