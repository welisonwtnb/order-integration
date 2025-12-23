"""
Order data model
"""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Index
from sqlalchemy.sql import func
from src.models.base import Base


class Order(Base):
    """
    Orders table

    Stores orders processed from System A and sent to System B
    """
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="Internal database ID")
    order_id = Column(Integer, nullable=False, unique=True, index=True, comment="Order ID from source system")
    customer = Column(String(255), nullable=False, comment="Customer name")
    amount = Column(Numeric(10, 2), nullable=False, comment="Order total amount")
    status = Column(String(50), nullable=False, index=True, comment="Order status (PENDENTE, APROVADO, CANCELADO)")

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, comment="Record creation timestamp")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False, comment="Last update timestamp")
    sent_to_api_at = Column(DateTime(timezone=True), nullable=True, comment="API submission timestamp")

    __table_args__ = (
        Index('ix_orders_status_amount', 'status', 'amount'),
        {'comment': 'Orders integrated between System A and System B'}
    )

    def __repr__(self):
        return f"<Order(order_id={self.order_id}, customer='{self.customer}', amount={self.amount}, status='{self.status}')>"

    def to_dict(self):
        """Convert object to dictionary"""
        return {
            'id': self.id,
            'order_id': self.order_id,
            'customer': self.customer,
            'amount': float(self.amount) if self.amount else 0.0,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'sent_to_api_at': self.sent_to_api_at.isoformat() if self.sent_to_api_at else None,
        }
