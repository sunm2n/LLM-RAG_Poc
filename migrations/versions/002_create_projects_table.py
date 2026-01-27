"""Create projects table

Revision ID: 002
Revises: 001
Create Date: 2026-01-26 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create projects table with indexes."""

    # Create projects table
    op.create_table(
        'projects',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('expected_duration_months', sa.Integer(), nullable=True),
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
    op.create_index('idx_projects_name', 'projects', ['name'])

    # Create HNSW index for vector similarity search
    op.execute(
        'CREATE INDEX idx_projects_embedding ON projects '
        'USING hnsw (embedding vector_cosine_ops)'
    )

    # Create trigger for auto-updating updated_at (reuse existing function)
    op.execute("""
        CREATE TRIGGER update_projects_updated_at
        BEFORE UPDATE ON projects
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();
    """)


def downgrade() -> None:
    """Drop projects table and related objects."""

    # Drop trigger
    op.execute('DROP TRIGGER IF EXISTS update_projects_updated_at ON projects')

    # Drop indexes
    op.execute('DROP INDEX IF EXISTS idx_projects_embedding')
    op.drop_index('idx_projects_name', table_name='projects')

    # Drop table
    op.drop_table('projects')
