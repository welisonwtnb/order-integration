"""
Order Integration System
Processes orders from CSV file and integrates with external API
"""
import sys
from datetime import datetime
from typing import List, Dict

from src.config import settings
from src.utils.logger import setup_logging, get_logger
from src.services.csv_reader import CSVReader, CSVReaderError
from src.services.transformer import DataTransformer
from src.services.api_client import APIClient, APIClientError
from src.database.connection import get_database
from src.database.repository import OrderRepository
from src.services.report_generator import ReportGenerator

setup_logging()
logger = get_logger(__name__)


class OrderIntegrationProcessor:
    """Main processor for order integration workflow"""

    def __init__(self):
        """Initialize processor with required services"""
        self.csv_reader = CSVReader()
        self.transformer = DataTransformer()
        self.api_client = APIClient()
        self.db = get_database()
        self.repository = OrderRepository()
        self.report_generator = ReportGenerator()

        self.stats = {
            'total_read': 0,
            'total_transformed': 0,
            'total_sent_to_api': 0,
            'total_saved_to_db': 0,
            'errors': 0
        }

    def process_orders(self) -> bool:
        """
        Main processing workflow

        Returns:
            True if processing completed successfully
        """
        try:
            logger.info("step_1_reading_csv")
            raw_orders = self._read_orders_from_csv()
            if not raw_orders:
                logger.warning("no_orders_found_in_csv")
                return False

            logger.info("step_2_transforming_orders")
            transformed_orders = self._transform_orders(raw_orders)

            logger.info("step_3_processing_orders", count=len(transformed_orders))
            self._process_each_order(transformed_orders)

            logger.info("step_4_generating_reports")
            self._generate_reports()

            self._display_summary()

            return True

        except CSVReaderError as e:
            logger.error("csv_reading_failed", error=str(e))
            return False
        except Exception as e:
            logger.error("processing_failed", error=str(e), exc_info=True)
            return False

    def _read_orders_from_csv(self) -> List[Dict]:
        """Read and validate orders from CSV file"""
        orders = self.csv_reader.get_orders()
        self.stats['total_read'] = len(orders)
        logger.info("orders_read_from_csv", count=len(orders))
        return orders

    def _transform_orders(self, raw_orders: List[Dict]) -> List[Dict]:
        """Transform and validate all orders"""
        transformed = []

        for order in raw_orders:
            try:
                transformed_order = self.transformer.transform_order(order)
                self.transformer.validate_order(transformed_order)
                transformed.append(transformed_order)
            except ValueError as e:
                logger.error("order_transformation_failed", order=order, error=str(e))
                self.stats['errors'] += 1

        self.stats['total_transformed'] = len(transformed)
        logger.info("orders_transformed", count=len(transformed))
        return transformed

    def _process_each_order(self, orders: List[Dict]):
        """Process each order: send to API and save to database"""
        for idx, order in enumerate(orders, 1):
            try:
                logger.info(
                    "processing_order",
                    progress=f"{idx}/{len(orders)}",
                    order_id=order['id_pedido']
                )

                db_data = self.transformer.prepare_for_database(order)

                if self.repository.order_exists(db_data['order_id']):
                    logger.warning("order_already_exists", order_id=db_data['order_id'])
                    continue

                self.repository.create_order(db_data)
                self.stats['total_saved_to_db'] += 1

                api_data = self.transformer.prepare_for_api(order)
                api_response = self.api_client.send_order(api_data)

                if api_response['success']:
                    self.repository.update_api_sent_timestamp(
                        db_data['order_id'],
                        datetime.fromisoformat(api_response['sent_at'])
                    )
                    self.stats['total_sent_to_api'] += 1

            except APIClientError as e:
                logger.error("api_submission_failed", order_id=order['id_pedido'], error=str(e))
                self.stats['errors'] += 1
            except Exception as e:
                logger.error("order_processing_failed", order_id=order['id_pedido'], error=str(e))
                self.stats['errors'] += 1

    def _generate_reports(self):
        """Generate CSV reports with order summaries"""
        try:
            summary_data = self.repository.get_summary_by_status()

            report_path = self.report_generator.generate_summary_report(summary_data)

            table = self.report_generator.generate_summary_table(summary_data)
            logger.info("report_summary_table", table=f"\n{table}")

            logger.info("report_generated_successfully", path=str(report_path))

        except Exception as e:
            logger.error("report_generation_failed", error=str(e))

    def _display_summary(self):
        """Display processing summary"""
        logger.info("=" * 70)
        logger.info("PROCESSING SUMMARY")
        logger.info("=" * 70)
        logger.info(f"Orders read from CSV:     {self.stats['total_read']}")
        logger.info(f"Orders transformed:       {self.stats['total_transformed']}")
        logger.info(f"Orders saved to database: {self.stats['total_saved_to_db']}")
        logger.info(f"Orders sent to API:       {self.stats['total_sent_to_api']}")
        logger.info(f"Errors encountered:       {self.stats['errors']}")
        logger.info("=" * 70)


def main():
    """Main application entry point"""
    logger.info("=" * 70)
    logger.info("ORDER INTEGRATION SYSTEM STARTED")
    logger.info("=" * 70)

    logger.info("configuration", config={
        "database_url": settings.database_url.split('@')[1] if '@' in settings.database_url else settings.database_url,
        "api_base_url": settings.api_base_url,
        "csv_file": str(settings.data_dir / settings.csv_filename),
        "reports_dir": str(settings.reports_dir)
    })

    try:
        db = get_database()
        if not db.test_connection():
            logger.error("database_connection_failed")
            sys.exit(1)

        logger.info("database_connection_successful")

        api_client = APIClient()
        if not api_client.health_check():
            logger.warning("api_health_check_failed_continuing_anyway")

        processor = OrderIntegrationProcessor()
        success = processor.process_orders()

        if success:
            logger.info("=" * 70)
            logger.info("ORDER INTEGRATION COMPLETED SUCCESSFULLY")
            logger.info("=" * 70)
            sys.exit(0)
        else:
            logger.error("ORDER INTEGRATION FAILED")
            sys.exit(1)

    except KeyboardInterrupt:
        logger.info("process_interrupted_by_user")
        sys.exit(0)
    except Exception as e:
        logger.error("unexpected_error", error=str(e), exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
