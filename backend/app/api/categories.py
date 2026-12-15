from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..core.deps import get_current_user
from ..database.session import get_db
from ..schemas.category import CategoryCreate, CategoryResponse
from ..services.category_service import get_categories, create_category, update_category, delete_category

router = APIRouter(prefix="/categories", tags=["categories"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    return get_categories(db)


@router.post("", response_model=CategoryResponse, status_code=201)
def create_new_category(req: CategoryCreate, db: Session = Depends(get_db)):
    return create_category(db, req.name, req.description, req.depreciation_rate)


@router.put("/{cat_id}", response_model=CategoryResponse)
def update_existing_category(cat_id: str, req: CategoryCreate, db: Session = Depends(get_db)):
    cat = update_category(db, cat_id, name=req.name, description=req.description, depreciation_rate=req.depreciation_rate)
    if not cat:
        raise HTTPException(status_code=404, detail="Категорію не знайдено")
    return cat


@router.delete("/{cat_id}")
def delete_existing_category(cat_id: str, db: Session = Depends(get_db)):
    if not delete_category(db, cat_id):
        raise HTTPException(status_code=404, detail="Категорію не знайдено")
    return {"detail": "Категорію видалено"}
