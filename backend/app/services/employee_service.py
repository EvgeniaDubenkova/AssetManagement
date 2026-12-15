from typing import List, Optional

from sqlalchemy.orm import Session

from ..models.employee import Employee
import uuid


def get_employees(
    db: Session,
    department_id: Optional[str] = None,
    search: Optional[str] = None,
) -> List[Employee]:
    query = db.query(Employee)
    if department_id:
        query = query.filter(Employee.department_id == department_id)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Employee.full_name.ilike(pattern))
            | (Employee.position.ilike(pattern))
        )
    return query.all()


def get_employee_by_id(db: Session, emp_id: str) -> Optional[Employee]:
    return db.query(Employee).filter(Employee.id == emp_id).first()


def create_employee(
    db: Session,
    full_name: str,
    position: str,
    department_id: str,
    phone: str = "",
    email: str = "",
    employment_status: str = "ACTIVE",
) -> Employee:
    emp = Employee(
        id=str(uuid.uuid4())[:8],
        full_name=full_name,
        position=position,
        department_id=department_id,
        phone=phone,
        email=email,
        employment_status=employment_status,
    )
    db.add(emp)
    db.commit()
    db.refresh(emp)
    return emp


def update_employee(db: Session, emp_id: str, **kwargs) -> Optional[Employee]:
    emp = get_employee_by_id(db, emp_id)
    if not emp:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(emp, key):
            setattr(emp, key, value)
    db.commit()
    db.refresh(emp)
    return emp


def delete_employee(db: Session, emp_id: str) -> bool:
    emp = get_employee_by_id(db, emp_id)
    if not emp:
        return False
    db.delete(emp)
    db.commit()
    return True
