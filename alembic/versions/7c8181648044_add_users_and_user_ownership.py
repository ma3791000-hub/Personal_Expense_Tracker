
"""add users and user ownership

Revision ID: 7c8181648044
Revises: 231e86ee1cd4
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "7c8181648044"
down_revision: Union[str, Sequence[str], None] = "231e86ee1cd4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create users table
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index("ix_users_id", "users", ["id"], unique=False)
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # 2. Add user_id to categories and replace global uniqueness
    with op.batch_alter_table("categories", schema=None) as batch_op:
        batch_op.drop_index("ix_categories_name")
        batch_op.add_column(
            sa.Column("user_id", sa.Integer(), nullable=True)
        )
        batch_op.create_foreign_key(
            "fk_categories_user_id_users",
            "users",
            ["user_id"],
            ["id"],
        )
        batch_op.create_unique_constraint(
            "uq_category_user_name",
            ["user_id", "name"],
        )
        batch_op.alter_column(
            "user_id",
            existing_type=sa.Integer(),
            nullable=False,
        )

    op.create_index(
        "ix_categories_user_id",
        "categories",
        ["user_id"],
        unique=False,
    )

    # 3. Add user_id to expenses
    with op.batch_alter_table("expenses", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("user_id", sa.Integer(), nullable=True)
        )
        batch_op.create_foreign_key(
            "fk_expenses_user_id_users",
            "users",
            ["user_id"],
            ["id"],
        )
        batch_op.alter_column(
            "user_id",
            existing_type=sa.Integer(),
            nullable=False,
        )

    op.create_index(
        "ix_expenses_user_id",
        "expenses",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_expenses_user_id", table_name="expenses")

    with op.batch_alter_table("expenses", schema=None) as batch_op:
        batch_op.drop_constraint(
            "fk_expenses_user_id_users",
            type_="foreignkey",
        )
        batch_op.drop_column("user_id")

    op.drop_index("ix_categories_user_id", table_name="categories")

    with op.batch_alter_table("categories", schema=None) as batch_op:
        batch_op.drop_constraint(
            "fk_categories_user_id_users",
            type_="foreignkey",
        )
        batch_op.drop_constraint(
            "uq_category_user_name",
            type_="unique",
        )
        batch_op.drop_column("user_id")
        batch_op.create_index(
            "ix_categories_name",
            ["name"],
            unique=True,
        )

    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")
