from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database import get_db
from app.dates import normalize_range
from app.models import Category, Expense
from app.schemas import (
    CategorySummary,
    ExpenseSummaryResponse
)

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)


@router.get("/summary", response_model=ExpenseSummaryResponse)
def get_expense_summary(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    db: Session = Depends(get_db)
):
    start_date, end_date = normalize_range(start_date, end_date)
    results = db.execute(
        select(
            Category.id,
            Category.name,
            func.sum(Expense.amount).label("total_spent")
        )
        .join(Expense, Expense.category_id == Category.id)
        .where(
            Expense.spent_at >= start_date,
            Expense.spent_at <= end_date
        )
        .group_by(Category.id, Category.name)
        .order_by(Category.name)
    ).all()

    categories = [
        CategorySummary(
            category_id=row.id,
            category_name=row.name,
            total_spent=row.total_spent
        )
        for row in results
    ]

    grand_total = sum(
        (item.total_spent for item in categories),
        start=0
    )

    return ExpenseSummaryResponse(
        start_date=start_date,
        end_date=end_date,
        grand_total=grand_total,
        categories=categories
    )
