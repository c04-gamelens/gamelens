"""add sessione and schema fixes

Revision ID: 9c9bb82d4bf8
Revises: c1c8a781192f
Create Date: 2026-12-22 21:58:11.125029

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9c9bb82d4bf8"
down_revision: str | Sequence[str] | None = "c1c8a781192f"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "sessione",
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("account_id", sa.BigInteger(), nullable=False),
        sa.Column("client", sa.String(length=16), server_default=sa.text("'web'"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("client IN ('web', 'desktop')", name="ck_sessione_client"),
        sa.ForeignKeyConstraint(["account_id"], ["account.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("token_hash"),
    )
    op.create_index("ix_sessione_account", "sessione", ["account_id"], unique=False)
    op.create_index("ix_sessione_expires", "sessione", ["expires_at"], unique=False)

    op.drop_constraint("uq_nickname", "utente", type_="unique")
    op.drop_constraint("ck_prov_durata", "provvedimento_disciplinare", type_="check")
    op.create_check_constraint(
        "ck_prov_durata",
        "provvedimento_disciplinare",
        "durata > INTERVAL '0'",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_prov_durata", "provvedimento_disciplinare", type_="check")
    op.create_check_constraint(
        "ck_prov_durata",
        "provvedimento_disciplinare",
        "durata IS NULL OR durata > INTERVAL '0'",
    )
    op.create_unique_constraint("uq_nickname", "utente", ["nickname"])

    op.drop_index("ix_sessione_expires", table_name="sessione")
    op.drop_index("ix_sessione_account", table_name="sessione")
    op.drop_table("sessione")
