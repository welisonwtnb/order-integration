"""create orders table

Revision ID: 001
Revises:
Create Date: 2025-12-22 07:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create orders table"""
    op.create_table(
        'orders',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='Internal database ID'),
        sa.Column('order_id', sa.Integer(), nullable=False, comment='Order ID from source system'),
        sa.Column('customer', sa.String(length=255), nullable=False, comment='Customer name'),
        sa.Column('amount', sa.Numeric(precision=10, scale=2), nullable=False, comment='Order total amount'),
        sa.Column('status', sa.String(length=50), nullable=False, comment='Order status (PENDENTE, APROVADO, CANCELADO)'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False, comment='Record creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False, comment='Last update timestamp'),
        sa.Column('sent_to_api_at', sa.DateTime(timezone=True), nullable=True, comment='API submission timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('order_id'),
        comment='Orders integrated between System A and System B'
    )

    op.create_index('ix_orders_status', 'orders', ['status'], unique=False)
    op.create_index('ix_orders_status_amount', 'orders', ['status', 'amount'], unique=False)


def downgrade() -> None:
    """Drop orders table"""
    op.drop_index('ix_orders_status_amount', table_name='orders')
    op.drop_index('ix_orders_status', table_name='orders')
    op.drop_index('ix_orders_order_id', table_name='orders')
    op.drop_table('orders')
