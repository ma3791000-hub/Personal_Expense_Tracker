from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Category, Expense
from app.schemas import CategoryCreate, CategoryResponse
from app.security import verify_api_key


router = APIRouter(
    prefix="/api/categories",
    tags=["Categories"]
)
@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED
)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    _: bool = Depends(verify_api_key)
):
    existing = db.scalar(
        select(Category.id).where(
            func.lower(Category.name) == category_data.name.lower()
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category with this name already exists"
        )

    category = Category(name=category_data.name)

    db.add(category)

    try:
        db.commit()
        db.refresh(category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category with this name already exists"
        )

    return category

@router.get(
    "/",
    response_model=list[CategoryResponse]
)
def get_categories(
    db: Session = Depends(get_db)
):
    result = db.execute(
        select(Category).order_by(Category.id)
    )

    return result.scalars().all()

@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _: bool = Depends(verify_api_key)
):
    category = db.get(Category, category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    expense_exists = db.scalar(
        select(Expense.id)
        .where(Expense.category_id == category_id)
        .limit(1)
    )

    if expense_exists is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete category because expenses are linked to it"
        )

    db.delete(category)
    db.commit()

    return None
