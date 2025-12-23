"""
Report Generator Service
Generates CSV reports from order data
"""
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ReportGenerator:
    """Generates CSV reports from order summaries"""

    def __init__(self, output_dir: Path = None):
        """
        Initialize report generator

        Args:
            output_dir: Directory for output reports (defaults to settings.reports_dir)
        """
        self.output_dir = output_dir or settings.reports_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info("report_generator_initialized", output_dir=str(self.output_dir))

    def generate_summary_report(self, summary_data: List[Dict], filename: str = None) -> Path:
        """
        Generate summary report CSV with total orders and total amount by status

        Args:
            summary_data: List of dictionaries with status, total_orders, total_amount
            filename: Custom filename (defaults to timestamped name)

        Returns:
            Path to generated report file
        """
        try:
            df = pd.DataFrame(summary_data)

            if not df.empty:
                df = df[['status', 'total_orders', 'total_amount']]

                df = df.sort_values('status')

                totals = {
                    'status': 'TOTAL',
                    'total_orders': df['total_orders'].sum(),
                    'total_amount': df['total_amount'].sum()
                }
                df = pd.concat([df, pd.DataFrame([totals])], ignore_index=True)

            if filename is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"order_summary_{timestamp}.csv"

            report_path = self.output_dir / filename

            df.to_csv(
                report_path,
                index=False,
                encoding='utf-8',
                float_format='%.2f'
            )

            logger.info(
                "summary_report_generated",
                filename=filename,
                path=str(report_path),
                rows=len(df)
            )

            return report_path

        except Exception as e:
            logger.error("report_generation_failed", error=str(e))
            raise

    def generate_detailed_report(self, orders: List[Dict], filename: str = None) -> Path:
        """
        Generate detailed report with all order information

        Args:
            orders: List of order dictionaries
            filename: Custom filename (defaults to timestamped name)

        Returns:
            Path to generated report file
        """
        try:
            df = pd.DataFrame(orders)

            if filename is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"order_details_{timestamp}.csv"

            report_path = self.output_dir / filename

            df.to_csv(
                report_path,
                index=False,
                encoding='utf-8'
            )

            logger.info(
                "detailed_report_generated",
                filename=filename,
                path=str(report_path),
                rows=len(df)
            )

            return report_path

        except Exception as e:
            logger.error("detailed_report_generation_failed", error=str(e))
            raise

    def format_currency(self, amount: float) -> str:
        """
        Format amount as Brazilian currency

        Args:
            amount: Numeric amount

        Returns:
            Formatted string (e.g., "R$ 1.234,56")
        """
        return f"R$ {amount:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

    def generate_summary_table(self, summary_data: List[Dict]) -> str:
        """
        Generate formatted text table of summary data

        Args:
            summary_data: List of dictionaries with status, total_orders, total_amount

        Returns:
            Formatted table as string
        """
        if not summary_data:
            return "No data available"

        max_status_len = max(len(item['status']) for item in summary_data)
        max_status_len = max(max_status_len, len('STATUS'))

        lines = []
        lines.append("=" * 70)
        lines.append(f"{'STATUS':<{max_status_len}} | {'PEDIDOS':>10} | {'VALOR TOTAL':>20}")
        lines.append("=" * 70)

        total_orders = 0
        total_amount = 0.0

        for item in sorted(summary_data, key=lambda x: x['status']):
            status = item['status']
            orders = item['total_orders']
            amount = item['total_amount']

            total_orders += orders
            total_amount += amount

            formatted_amount = self.format_currency(amount)
            lines.append(f"{status:<{max_status_len}} | {orders:>10} | {formatted_amount:>20}")

        lines.append("-" * 70)
        formatted_total = self.format_currency(total_amount)
        lines.append(f"{'TOTAL':<{max_status_len}} | {total_orders:>10} | {formatted_total:>20}")
        lines.append("=" * 70)

        return "\n".join(lines)
