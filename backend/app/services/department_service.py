from typing import List, Optional

from sqlalchemy.orm import Session

from ..models.department import Department
import uuid


def get_departments(db: Session) -> List[Department]:
    return db.query(Department).all()


def get_department_by_id(db: Session, dept_id: str) -> Optional[Department]:
    return db.query(Department).filter(Department.id == dept_id).first()


def create_department(db: Session, name: str, description: str = "", head_employee_id: Optional[str] = None) -> Department:
    dept = Department(
        id=str(uuid.uuid4())[:8],
        name=name,
        description=description,
        head_employee_id=head_employee_id,
    )
    db.add(dept)
    db.commit()
    db.refresh(dept)
    return dept


def update_department(db: Session, dept_id: str, **kwargs) -> Optional[Department]:
    dept = get_department_by_id(db, dept_id)
    if not dept:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(dept, key):
            setattr(dept, key, value)
    db.commit()
    db.refresh(dept)
    return dept


def delete_department(db: Session, dept_id: str) -> bool:
    dept = get_department_by_id(db, dept_id)
    if not dept:
        return False
    db.delete(dept)
    db.commit()
    return True
