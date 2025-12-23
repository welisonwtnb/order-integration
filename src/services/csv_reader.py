"""
CSV Reader Service
Reads and validates order data from CSV files
"""
import pandas as pd
from pathlib import Path
from typing import List, Dict
from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CSVReaderError(Exception):
    """Custom exception for CSV reading errors"""
    pass


class CSVReader:
    """Handles reading and initial validation of CSV files"""

    REQUIRED_COLUMNS = ['id_pedido', 'cliente', 'valor', 'status']

    def __init__(self, file_path: Path = None):
        """
        Initialize CSV reader

        Args:
            file_path: Path to CSV file (defaults to settings.data_dir / settings.csv_filename)
        """
        if file_path is None:
            self.file_path = settings.data_dir / settings.csv_filename
        else:
            self.file_path = file_path

        logger.info("csv_reader_initialized", file_path=str(self.file_path))

    def validate_file_exists(self) -> bool:
        """
        Check if CSV file exists

        Returns:
            True if file exists, False otherwise
        """
        exists = self.file_path.exists()
        if not exists:
            logger.error("csv_file_not_found", file_path=str(self.file_path))
        return exists

    def read_csv(self) -> pd.DataFrame:
        """
        Read CSV file and return as DataFrame

        Returns:
            DataFrame with order data

        Raises:
            CSVReaderError: If file doesn't exist or has invalid format
        """
        if not self.validate_file_exists():
            raise CSVReaderError(f"CSV file not found: {self.file_path}")

        try:
            logger.info("reading_csv_file", file_path=str(self.file_path))

            df = pd.read_csv(
                self.file_path,
                encoding=settings.csv_encoding,
                sep=';',
                dtype={
                    'id_pedido': int,
                    'cliente': str,
                    'status': str
                }
            )

            df['valor'] = df['valor'].astype(str).str.replace(',', '').astype(float)

            logger.info("csv_file_read_successfully", rows=len(df))
            return df

        except FileNotFoundError:
            raise CSVReaderError(f"File not found: {self.file_path}")
        except pd.errors.EmptyDataError:
            raise CSVReaderError(f"CSV file is empty: {self.file_path}")
        except Exception as e:
            logger.error("csv_reading_error", error=str(e))
            raise CSVReaderError(f"Error reading CSV: {str(e)}")

    def validate_columns(self, df: pd.DataFrame) -> bool:
        """
        Validate that DataFrame has all required columns

        Args:
            df: DataFrame to validate

        Returns:
            True if valid, False otherwise
        """
        missing_columns = set(self.REQUIRED_COLUMNS) - set(df.columns)

        if missing_columns:
            logger.error("missing_csv_columns", missing=list(missing_columns))
            raise CSVReaderError(f"Missing required columns: {missing_columns}")

        logger.info("csv_columns_validated", columns=list(df.columns))
        return True

    def get_orders(self) -> List[Dict]:
        """
        Read CSV and return list of order dictionaries

        Returns:
            List of order dictionaries with keys: id_pedido, cliente, valor, status

        Raises:
            CSVReaderError: If file reading or validation fails
        """
        df = self.read_csv()
        self.validate_columns(df)

        initial_count = len(df)
        df = df.dropna()
        if len(df) < initial_count:
            logger.warning("null_rows_removed", removed=initial_count - len(df))

        orders = df.to_dict('records')

        logger.info("orders_extracted_from_csv", count=len(orders))
        return orders
