"""Create developer_reports table with pgvector

Revision ID: 001
Revises:
Create Date: 2026-01-25 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create developer_reports table with indexes."""

    # Enable pgvector extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')

    # Create developer_reports table
    op.create_table(
        'developer_reports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(length=100), nullable=False),
        sa.Column('raw_data', JSONB(), nullable=False),
        sa.Column('embedding', Vector(1536), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('CURRENT_TIMESTAMP'),
            nullable=False
        ),
        sa.Column(
            'updated_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('CURRENT_TIMESTAMP'),
            nullable=False
        ),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes
    op.create_index('idx_developer_reports_user_id', 'developer_reports', ['user_id'], unique=True)
    op.create_index('idx_developer_reports_raw_data', 'developer_reports', ['raw_data'], postgresql_using='gin')

    # Create HNSW index for vector similarity search
    op.execute(
        'CREATE INDEX idx_developer_reports_embedding ON developer_reports '
        'USING hnsw (embedding vector_cosine_ops)'
    )

    # Create GIN indexes for specific JSONB paths (for faster filtering)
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

    # Create trigger function for auto-updating updated_at
    op.execute("""
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ language 'plpgsql';
    """)

    # Create trigger
    op.execute("""
        CREATE TRIGGER update_developer_reports_updated_at
        BEFORE UPDATE ON developer_reports
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();
    """)


def downgrade() -> None:
    """Drop developer_reports table and related objects."""

    # Drop trigger
    op.execute('DROP TRIGGER IF EXISTS update_developer_reports_updated_at ON developer_reports')

    # Drop trigger function
    op.execute('DROP FUNCTION IF EXISTS update_updated_at_column()')

    # Drop indexes (some will be dropped automatically with the table)
    op.execute('DROP INDEX IF EXISTS idx_tech_stack_databases')
    op.execute('DROP INDEX IF EXISTS idx_tech_stack_frameworks')
    op.execute('DROP INDEX IF EXISTS idx_tech_stack_languages')
    op.execute('DROP INDEX IF EXISTS idx_developer_reports_embedding')

    # Drop table
    op.drop_table('developer_reports')

    # Note: We don't drop the vector extension as other tables might use it
