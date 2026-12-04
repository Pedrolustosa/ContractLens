from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.execute(sa.text("DELETE FROM contract_chunks"))
    op.execute(sa.text("DELETE FROM financing_scenarios"))
    op.execute(sa.text("DELETE FROM analyses"))
    op.execute(sa.text("DELETE FROM contracts"))

    with op.batch_alter_table("contracts") as batch:
        batch.add_column(sa.Column("owner_id", sa.Uuid(), nullable=False))
        batch.create_index("ix_contracts_owner_id", ["owner_id"])

    with op.batch_alter_table("analyses") as batch:
        batch.add_column(sa.Column("owner_id", sa.Uuid(), nullable=False))
        batch.create_index("ix_analyses_owner_id", ["owner_id"])


def downgrade() -> None:
    with op.batch_alter_table("analyses") as batch:
        batch.drop_index("ix_analyses_owner_id")
        batch.drop_column("owner_id")
    with op.batch_alter_table("contracts") as batch:
        batch.drop_index("ix_contracts_owner_id")
        batch.drop_column("owner_id")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
