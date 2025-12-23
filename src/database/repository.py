"""
Order Repository
Data access layer for order operations
"""
from typing import List, Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.models.order import Order
from src.database.connection import get_database
from src.utils.logger import get_logger

logger = get_logger(__name__)


class OrderRepository:
    """Repository pattern for Order data access"""

    def __init__(self, session: Session = None):
        """
        Initialize repository

        Args:
            session: SQLAlchemy session (if None, will use connection pool)
        """
        self.session = session
        self.db = get_database()

    def create_order(self, order_data: Dict) -> Order:
        """
        Create a new order in the database

        Args:
            order_data: Dictionary with order fields (order_id, customer, amount, status)

        Returns:
            Created Order instance

        Raises:
            Exception if order_id already exists or other database errors
        """
        try:
            order_id = order_data['order_id']
            order = Order(
                order_id=order_id,
                customer=order_data['customer'],
                amount=order_data['amount'],
                status=order_data['status']
            )

            if self.session:
                self.session.add(order)
                self.session.flush()
            else:
                with self.db.session_scope() as session:
                    session.add(order)

            logger.info("order_created_in_database", order_id=order_id)
            return order

        except Exception as e:
            logger.error("order_creation_failed", order_id=order_data.get('order_id'), error=str(e))
            raise

    def update_api_sent_timestamp(self, order_id: int, sent_at: datetime = None):
        """
        Update the sent_to_api_at timestamp for an order

        Args:
            order_id: Order ID to update
            sent_at: Timestamp (defaults to current UTC time)
        """
        if sent_at is None:
            sent_at = datetime.utcnow()

        try:
            if self.session:
                order = self.session.query(Order).filter(Order.order_id == order_id).first()
                if order:
                    order.sent_to_api_at = sent_at
                    self.session.flush()
            else:
                with self.db.session_scope() as session:
                    order = session.query(Order).filter(Order.order_id == order_id).first()
                    if order:
                        order.sent_to_api_at = sent_at

            logger.info("order_api_timestamp_updated", order_id=order_id, sent_at=sent_at.isoformat())

        except Exception as e:
            logger.error("timestamp_update_failed", order_id=order_id, error=str(e))
            raise

    def get_order_by_id(self, order_id: int) -> Optional[Order]:
        """
        Get order by order_id

        Args:
            order_id: Order ID to search

        Returns:
            Order instance or None if not found
        """
        try:
            if self.session:
                order = self.session.query(Order).filter(Order.order_id == order_id).first()
            else:
                with self.db.session_scope() as session:
                    order = session.query(Order).filter(Order.order_id == order_id).first()

            return order

        except Exception as e:
            logger.error("order_retrieval_failed", order_id=order_id, error=str(e))
            raise

    def order_exists(self, order_id: int) -> bool:
        """
        Check if order exists in database

        Args:
            order_id: Order ID to check

        Returns:
            True if exists, False otherwise
        """
        order = self.get_order_by_id(order_id)
        return order is not None

    def get_all_orders(self) -> List[Order]:
        """
        Get all orders from database

        Returns:
            List of Order instances
        """
        try:
            if self.session:
                orders = self.session.query(Order).all()
            else:
                with self.db.session_scope() as session:
                    orders = session.query(Order).all()

            logger.info("orders_retrieved", count=len(orders))
            return orders

        except Exception as e:
            logger.error("orders_retrieval_failed", error=str(e))
            raise

    def get_summary_by_status(self) -> List[Dict]:
        """
        Get order summary grouped by status

        Returns:
            List of dictionaries with status, total_orders, and total_amount
        """
        try:
            if self.session:
                results = self.session.query(
                    Order.status,
                    func.count(Order.id).label('total_orders'),
                    func.sum(Order.amount).label('total_amount')
                ).group_by(Order.status).all()
            else:
                with self.db.session_scope() as session:
                    results = session.query(
                        Order.status,
                        func.count(Order.id).label('total_orders'),
                        func.sum(Order.amount).label('total_amount')
                    ).group_by(Order.status).all()

            summary = [
                {
                    'status': row.status,
                    'total_orders': row.total_orders,
                    'total_amount': float(row.total_amount) if row.total_amount else 0.0
                }
                for row in results
            ]

            logger.info("summary_generated", groups=len(summary))
            return summary

        except Exception as e:
            logger.error("summary_generation_failed", error=str(e))
            raise

    def bulk_create_orders(self, orders_data: List[Dict]) -> int:
        """
        Create multiple orders in a single transaction

        Args:
            orders_data: List of order dictionaries

        Returns:
            Number of orders created
        """
        try:
            orders = [
                Order(
                    order_id=data['order_id'],
                    customer=data['customer'],
                    amount=data['amount'],
                    status=data['status']
                )
                for data in orders_data
            ]

            if self.session:
                self.session.bulk_save_objects(orders)
                self.session.flush()
            else:
                with self.db.session_scope() as session:
                    session.bulk_save_objects(orders)

            logger.info("bulk_orders_created", count=len(orders))
            return len(orders)

        except Exception as e:
            logger.error("bulk_creation_failed", count=len(orders_data), error=str(e))
            raise
