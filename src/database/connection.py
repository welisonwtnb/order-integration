"""
Database Connection Management
Handles SQLAlchemy engine and session creation
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
from contextlib import contextmanager
from typing import Generator
from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class DatabaseConnection:
    """Manages database connections and sessions"""

    def __init__(self, database_url: str = None):
        """
        Initialize database connection

        Args:
            database_url: Database connection string (defaults to settings.database_url)
        """
        self.database_url = database_url or settings.database_url
        self.engine = None
        self.SessionLocal = None
        self._initialize_engine()

    def _initialize_engine(self):
        """Create SQLAlchemy engine and session factory"""
        try:
            logger.info("initializing_database_engine", url=self._mask_password(self.database_url))

            self.engine = create_engine(
                self.database_url,
                poolclass=NullPool,
                echo=False,
                future=True
            )

            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )

            logger.info("database_engine_initialized")

        except Exception as e:
            logger.error("database_engine_initialization_failed", error=str(e))
            raise

    @staticmethod
    def _mask_password(url: str) -> str:
        """Mask password in database URL for logging"""
        if '@' in url and ':' in url:
            parts = url.split('@')
            credentials = parts[0].split(':')
            if len(credentials) >= 3:
                credentials[2] = '****'
                parts[0] = ':'.join(credentials)
                return '@'.join(parts)
        return url

    def get_session(self) -> Session:
        """
        Create a new database session

        Returns:
            SQLAlchemy Session instance
        """
        return self.SessionLocal()

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """
        Provide a transactional scope for database operations

        Yields:
            SQLAlchemy Session

        Example:
            with db.session_scope() as session:
                session.add(order)
                session.commit()
        """
        session = self.get_session()
        try:
            yield session
            session.commit()
            logger.debug("database_transaction_committed")
        except Exception as e:
            session.rollback()
            logger.error("database_transaction_rolled_back", error=str(e))
            raise
        finally:
            session.close()
            logger.debug("database_session_closed")

    def test_connection(self) -> bool:
        """
        Test database connectivity

        Returns:
            True if connection successful, False otherwise
        """
        try:
            from sqlalchemy import text
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("database_connection_test_successful")
            return True
        except Exception as e:
            logger.error("database_connection_test_failed", error=str(e))
            return False

    def close(self):
        """Dispose of the engine"""
        if self.engine:
            self.engine.dispose()
            logger.info("database_engine_disposed")


_db_instance = None


def get_database() -> DatabaseConnection:
    """
    Get or create database connection singleton

    Returns:
        DatabaseConnection instance
    """
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseConnection()
    return _db_instance
