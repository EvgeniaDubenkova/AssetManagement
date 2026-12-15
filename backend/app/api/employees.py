from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..schemas.employee import EmployeeCreate, EmployeeResponse
from ..services.employee_service import get_employees, create_employee, get_employee_by_id, update_employee, delete_employee

router = APIRouter(prefix="/employees", tags=["employees"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[EmployeeResponse])
def list_employees(
    department_id: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    return get_employees(db, department_id, search)


@router.post("", response_model=EmployeeResponse, status_code=201)
def create_new_employee(req: EmployeeCreate, db: Session = Depends(get_db)):
    return create_employee(db, req.full_name, req.position, req.department_id, req.phone, req.email, req.employment_status)


@router.put("/{emp_id}", response_model=EmployeeResponse)
def update_existing_employee(emp_id: str, req: EmployeeCreate, db: Session = Depends(get_db)):
    emp = update_employee(db, emp_id, **req.model_dump())
    if not emp:
        raise HTTPException(status_code=404, detail="Працівника не знайдено")
    return emp


@router.delete("/{emp_id}")
def delete_existing_employee(emp_id: str, db: Session = Depends(get_db)):
    if not delete_employee(db, emp_id):
        raise HTTPException(status_code=404, detail="Працівника не знайдено")
    return {"detail": "Працівника видалено"}
