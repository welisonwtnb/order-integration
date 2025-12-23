"""
Data Transformer Service
Transforms and standardizes order data
"""
from typing import Dict
from src.utils.logger import get_logger

logger = get_logger(__name__)


class DataTransformer:
    """Handles data transformation and standardization"""

    STATUS_MAPPING = {
        'handling': 'PENDENTE',
        'payment-approved': 'APROVADO',
        'canceled': 'CANCELADO',
    }

    @staticmethod
    def normalize_status(status: str) -> str:
        """
        Normalize status to uppercase Portuguese standard

        Args:
            status: Original status string

        Returns:
            Normalized status (PENDENTE, APROVADO, or CANCELADO)
        """
        if not status:
            logger.warning("empty_status_received", status=status)
            return 'PENDENTE'

        normalized = status.strip().lower()

        standard_status = DataTransformer.STATUS_MAPPING.get(normalized)

        if standard_status is None:
            logger.warning("unknown_status", original=status, defaulting_to='PENDENTE')
            return 'PENDENTE'

        return standard_status

    @staticmethod
    def transform_order(order: Dict) -> Dict:
        """
        Transform a single order record

        Args:
            order: Raw order dictionary from CSV

        Returns:
            Transformed order dictionary ready for API and database
        """
        try:
            transformed = {
                'id_pedido': int(order['id_pedido']),
                'cliente': str(order['cliente']).strip(),
                'valor': float(order['valor']),
                'status': DataTransformer.normalize_status(order['status'])
            }

            logger.debug(
                "order_transformed",
                id_pedido=transformed['id_pedido'],
                original_status=order.get('status'),
                transformed_status=transformed['status']
            )

            return transformed

        except (KeyError, ValueError, TypeError) as e:
            logger.error(
                "order_transformation_error",
                order=order,
                error=str(e)
            )
            raise ValueError(f"Failed to transform order: {str(e)}")

    @staticmethod
    def validate_order(order: Dict) -> bool:
        """
        Validate transformed order data

        Args:
            order: Transformed order dictionary

        Returns:
            True if valid, raises ValueError if invalid
        """
        if not isinstance(order['id_pedido'], int) or order['id_pedido'] <= 0:
            raise ValueError(f"Invalid id_pedido: {order['id_pedido']}")

        if not order['cliente'] or len(order['cliente'].strip()) == 0:
            raise ValueError("Cliente cannot be empty")

        if not isinstance(order['valor'], (int, float)) or order['valor'] < 0:
            raise ValueError(f"Invalid valor: {order['valor']}")

        valid_statuses = set(DataTransformer.STATUS_MAPPING.values())
        if order['status'] not in valid_statuses:
            raise ValueError(f"Invalid status: {order['status']}")

        return True

    @staticmethod
    def prepare_for_api(order: Dict) -> Dict:
        """
        Prepare order data for API payload

        Args:
            order: Transformed order dictionary

        Returns:
            Dictionary formatted for API submission
        """
        return {
            'id_pedido': order['id_pedido'],
            'cliente': order['cliente'],
            'valor': order['valor'],
            'status': order['status']
        }

    @staticmethod
    def prepare_for_database(order: Dict) -> Dict:
        """
        Prepare order data for database insertion

        Args:
            order: Transformed order dictionary

        Returns:
            Dictionary with database column names
        """
        return {
            'order_id': order['id_pedido'],
            'customer': order['cliente'],
            'amount': order['valor'],
            'status': order['status']
        }
