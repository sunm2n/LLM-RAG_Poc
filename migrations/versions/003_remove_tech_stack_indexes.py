"""Remove tech stack GIN indexes

Revision ID: 003
Revises: 002
Create Date: 2026-01-26 11:00:00.000000

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Remove unused GIN indexes for tech stack filtering.

    These indexes are no longer needed as we've moved to pure vector search.
    Tech stack matching is now handled by rule-based logic in the application layer.
    """
    # Drop GIN indexes for tech stack JSONB paths
    op.execute('DROP INDEX IF EXISTS idx_tech_stack_languages')
    op.execute('DROP INDEX IF EXISTS idx_tech_stack_frameworks')
    op.execute('DROP INDEX IF EXISTS idx_tech_stack_databases')


def downgrade() -> None:
    """
    Recreate GIN indexes for tech stack filtering.

    Only needed if rolling back to hybrid search approach.
    """
    # Recreate GIN indexes
    op.execute(
        "CREATE INDEX idx_tech_stack_languages ON developer_reports "
        "USING GIN ((raw_data->'tech_stack'->'languages'))"
    )
    op.execute(
        "CREATE INDEX idx_tech_stack_frameworks ON developer_reports "
        "USING GIN ((raw_data->'tech_stack'->'frameworks'))"
    )
    op.execute(
        "CREATE INDEX idx_tech_stack_databases ON developer_reports "
        "USING GIN ((raw_data->'tech_stack'->'databases'))"
    )
