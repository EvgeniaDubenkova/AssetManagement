from typing import List, Optional

from sqlalchemy.orm import Session

from ..models.category import Category
import uuid


def get_categories(db: Session) -> List[Category]:
    return db.query(Category).all()


def get_category_by_id(db: Session, cat_id: str) -> Optional[Category]:
    return db.query(Category).filter(Category.id == cat_id).first()


def create_category(db: Session, name: str, description: str = "", depreciation_rate: float = 10.0) -> Category:
    cat = Category(id=str(uuid.uuid4())[:8], name=name, description=description, depreciation_rate=depreciation_rate)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def update_category(db: Session, cat_id: str, **kwargs) -> Optional[Category]:
    cat = get_category_by_id(db, cat_id)
    if not cat:
        return None
    for key, value in kwargs.items():
        if value is not None and hasattr(cat, key):
            setattr(cat, key, value)
    db.commit()
    db.refresh(cat)
    return cat


def delete_category(db: Session, cat_id: str) -> bool:
    cat = get_category_by_id(db, cat_id)
    if not cat:
        return False
    db.delete(cat)
    db.commit()
    return True
