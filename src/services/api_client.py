"""
API Client Service
Handles communication with external API (System B)
"""
import requests
from typing import Dict, Optional
from datetime import datetime
from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class APIClientError(Exception):
    """Custom exception for API client errors"""
    pass


class APIClient:
    """Handles HTTP requests to external API"""

    def __init__(self, base_url: str = None, timeout: int = None):
        """
        Initialize API client

        Args:
            base_url: Base URL for API (defaults to settings.api_base_url)
            timeout: Request timeout in seconds (defaults to settings.api_timeout)
        """
        self.base_url = base_url or settings.api_base_url
        self.timeout = timeout or settings.api_timeout
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'OrderIntegration/1.0'
        })

        logger.info("api_client_initialized", base_url=self.base_url, timeout=self.timeout)

    def send_order(self, order: Dict) -> Dict:
        """
        Send order to external API

        Args:
            order: Order data dictionary

        Returns:
            API response as dictionary

        Raises:
            APIClientError: If request fails
        """
        endpoint = f"{self.base_url}/posts"

        try:
            logger.info(
                "sending_order_to_api",
                order_id=order.get('id_pedido'),
                endpoint=endpoint
            )

            response = self.session.post(
                endpoint,
                json=order,
                timeout=self.timeout
            )

            response.raise_for_status()

            response_data = response.json()

            logger.info(
                "order_sent_successfully",
                order_id=order.get('id_pedido'),
                status_code=response.status_code,
                response_id=response_data.get('id')
            )

            return {
                'success': True,
                'status_code': response.status_code,
                'response': response_data,
                'sent_at': datetime.utcnow().isoformat()
            }

        except requests.exceptions.Timeout:
            logger.error(
                "api_request_timeout",
                order_id=order.get('id_pedido'),
                timeout=self.timeout
            )
            raise APIClientError(f"Request timeout after {self.timeout}s")

        except requests.exceptions.HTTPError as e:
            logger.error(
                "api_http_error",
                order_id=order.get('id_pedido'),
                status_code=e.response.status_code,
                error=str(e)
            )
            raise APIClientError(f"HTTP error: {e.response.status_code} - {str(e)}")

        except requests.exceptions.ConnectionError as e:
            logger.error(
                "api_connection_error",
                order_id=order.get('id_pedido'),
                error=str(e)
            )
            raise APIClientError(f"Connection error: {str(e)}")

        except requests.exceptions.RequestException as e:
            logger.error(
                "api_request_error",
                order_id=order.get('id_pedido'),
                error=str(e)
            )
            raise APIClientError(f"Request error: {str(e)}")

        except Exception as e:
            logger.error(
                "unexpected_api_error",
                order_id=order.get('id_pedido'),
                error=str(e)
            )
            raise APIClientError(f"Unexpected error: {str(e)}")

    def health_check(self) -> bool:
        """
        Check if API is accessible

        Returns:
            True if API is reachable, False otherwise
        """
        try:
            response = self.session.get(
                f"{self.base_url}/posts/1",
                timeout=5
            )
            is_healthy = response.status_code == 200

            logger.info("api_health_check", healthy=is_healthy, status_code=response.status_code)
            return is_healthy

        except Exception as e:
            logger.warning("api_health_check_failed", error=str(e))
            return False

    def close(self):
        """Close the HTTP session"""
        self.session.close()
        logger.info("api_client_session_closed")

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
