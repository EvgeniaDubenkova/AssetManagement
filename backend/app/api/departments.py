from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..schemas.department import DepartmentCreate, DepartmentResponse
from ..services.department_service import get_departments, create_department, get_department_by_id, update_department, delete_department

router = APIRouter(prefix="/departments", tags=["departments"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[DepartmentResponse])
def list_departments(db: Session = Depends(get_db)):
    return get_departments(db)


@router.post("", response_model=DepartmentResponse, status_code=201)
def create_new_department(req: DepartmentCreate, db: Session = Depends(get_db)):
    return create_department(db, req.name, req.description, req.head_employee_id)


@router.put("/{dept_id}", response_model=DepartmentResponse)
def update_existing_department(dept_id: str, req: DepartmentCreate, db: Session = Depends(get_db)):
    dept = update_department(db, dept_id, name=req.name, description=req.description, head_employee_id=req.head_employee_id)
    if not dept:
        raise HTTPException(status_code=404, detail="Підрозділ не знайдено")
    return dept


@router.delete("/{dept_id}")
def delete_existing_department(dept_id: str, db: Session = Depends(get_db)):
    if not delete_department(db, dept_id):
        raise HTTPException(status_code=404, detail="Підрозділ не знайдено")
    return {"detail": "Підрозділ видалено"}
