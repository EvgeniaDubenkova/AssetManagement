from pydantic import BaseModel
from typing import Optional


class DepartmentCreate(BaseModel):
    name: str
    description: str = ""
    head_employee_id: Optional[str] = None


class DepartmentResponse(BaseModel):
    id: str
    name: str
    description: str
    head_employee_id: Optional[str]

    class Config:
        from_attributes = True
