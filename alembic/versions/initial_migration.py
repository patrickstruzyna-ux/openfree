"""initial migration

Revision ID: 000000000000
Revises: 
Create Date: 2023-07-10 15:30:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic
revision = '000000000000'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    """Führe Schema-Upgrade durch."""
    # Erstelle Tabelle für Benutzerdaten
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('username', sa.String(length=50), nullable=False, unique=True),
        sa.Column('email', sa.String(length=255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )
    
    # Erstelle Tabelle für Anwendungsmetriken
    op.create_table(
        'application_metrics',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('metric_name', sa.String(length=100), nullable=False),
        sa.Column('metric_value', sa.Float(), nullable=False),
        sa.Column('timestamp', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )

def downgrade():
    """Führe Schema-Downgrade durch."""
    op.drop_table('application_metrics')
    op.drop_table('users')