import json
import unicodedata
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _normalize_text(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value)
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(without_accents.lower().split())


def upgrade() -> None:
    with op.batch_alter_table("contracts") as batch:
        batch.add_column(
            sa.Column(
                "filename_normalized",
                sa.String(255),
                nullable=False,
                server_default="",
            )
        )
        batch.create_index("ix_contracts_owner_created_at", ["owner_id", "created_at"])
        batch.create_index("ix_contracts_owner_filename", ["owner_id", "filename"])

    with op.batch_alter_table("analyses") as batch:
        batch.add_column(
            sa.Column("clause_count", sa.Integer(), nullable=False, server_default="0")
        )
        batch.add_column(
            sa.Column("high_risk_count", sa.Integer(), nullable=False, server_default="0")
        )
        batch.create_index("ix_analyses_contract_created_at", ["contract_id", "created_at"])
        batch.create_index("ix_analyses_owner_status", ["owner_id", "status"])

    connection = op.get_bind()
    contracts = connection.execute(sa.text("SELECT id, filename FROM contracts")).mappings().all()
    for row in contracts:
        connection.execute(
            sa.text(
                "UPDATE contracts SET filename_normalized = :filename_normalized WHERE id = :id"
            ),
            {"id": row["id"], "filename_normalized": _normalize_text(str(row["filename"]))},
        )

    analyses = connection.execute(sa.text("SELECT id, clauses FROM analyses")).mappings().all()
    for row in analyses:
        clauses_raw = (
            row["clauses"] if isinstance(row["clauses"], str) else json.dumps(row["clauses"])
        )
        clauses = json.loads(clauses_raw) if clauses_raw else []
        clause_count = len(clauses)
        high_risk_count = sum(1 for clause in clauses if str(clause.get("risk", "")) == "high")
        connection.execute(
            sa.text(
                "UPDATE analyses "
                "SET clause_count = :clause_count, high_risk_count = :high_risk_count "
                "WHERE id = :id",
            ),
            {"id": row["id"], "clause_count": clause_count, "high_risk_count": high_risk_count},
        )

    with op.batch_alter_table("contracts") as batch:
        batch.alter_column("filename_normalized", server_default=None)
    with op.batch_alter_table("analyses") as batch:
        batch.alter_column("clause_count", server_default=None)
        batch.alter_column("high_risk_count", server_default=None)


def downgrade() -> None:
    with op.batch_alter_table("analyses") as batch:
        batch.drop_index("ix_analyses_owner_status")
        batch.drop_index("ix_analyses_contract_created_at")
        batch.drop_column("high_risk_count")
        batch.drop_column("clause_count")

    with op.batch_alter_table("contracts") as batch:
        batch.drop_index("ix_contracts_owner_filename")
        batch.drop_index("ix_contracts_owner_created_at")
        batch.drop_column("filename_normalized")
