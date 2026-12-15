from pydantic import BaseModel
from typing import Optional


class EmployeeCreate(BaseModel):
    full_name: str
    position: str
    department_id: str
    phone: str = ""
    email: str = ""
    employment_status: str = "ACTIVE"


class EmployeeResponse(BaseModel):
    id: str
    full_name: str
    position: str
    department_id: str
    phone: str
    email: str
    employment_status: str

    class Config:
        from_attributes = True
