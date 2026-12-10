from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator
class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Category name cannot be empty")

        return value


class CategoryResponse(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)
class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    spent_at: datetime
    category_id: int = Field(gt=0)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Expense title cannot be empty")

        return value

    @field_validator("spent_at")
    @classmethod
    def validate_spent_at(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("spent_at must include timezone information")

        return value


class ExpenseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2
    )
    spent_at: datetime | None = None
    category_id: int | None = Field(default=None, gt=0)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("Expense title cannot be empty")

        return value

    @field_validator("spent_at")
    @classmethod
    def validate_spent_at(cls, value):
        if value is not None:
            if value.tzinfo is None or value.utcoffset() is None:
                raise ValueError(
                    "spent_at must include timezone information"
                )

        return value


class ExpenseResponse(BaseModel):
    id: int
    title: str
    amount: Decimal
    spent_at: datetime
    created_at: datetime
    category_id: int

    model_config = ConfigDict(from_attributes=True)
class CategorySummary(BaseModel):
    category_id: int
    category_name: str
    total_spent: Decimal


class ExpenseSummaryResponse(BaseModel):
    start_date: datetime
    end_date: datetime
    grand_total: Decimal
    categories: list[CategorySummary]