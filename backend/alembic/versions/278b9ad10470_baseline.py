"""baseline

Revision ID: 278b9ad10470
Revises:
Create Date: 2026-07-06 12:47:26.244281

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "278b9ad10470"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
