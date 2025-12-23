"""
Application configuration
Manages environment variables and settings
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Database
    database_url: str = Field(
        default="postgresql://orders_user:orders_pass@db:5432/orders_db",
        description="PostgreSQL connection string"
    )

    # API
    api_base_url: str = Field(
        default="https://jsonplaceholder.typicode.com",
        description="Base URL for external API"
    )
    api_timeout: int = Field(
        default=30,
        description="API request timeout in seconds"
    )

    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR)"
    )

    # Paths
    data_dir: Path = Field(
        default=Path("/app/data"),
        description="Directory containing input CSV files"
    )
    reports_dir: Path = Field(
        default=Path("/app/reports"),
        description="Directory for output reports"
    )
    logs_dir: Path = Field(
        default=Path("/app/logs"),
        description="Directory for application logs"
    )

    # CSV Processing
    csv_filename: str = Field(
        default="pedidos.csv",
        description="Name of the input CSV file"
    )
    csv_encoding: str = Field(
        default="utf-8",
        description="CSV file encoding"
    )

    # Processing
    batch_size: int = Field(
        default=100,
        description="Number of records to process in each batch"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        # Map environment variables to field names
        fields = {
            'database_url': {'env': 'DATABASE_URL'},
            'api_base_url': {'env': 'API_BASE_URL'},
            'log_level': {'env': 'LOG_LEVEL'},
        }


# Singleton instance
settings = Settings()