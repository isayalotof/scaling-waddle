"""Database connection and management."""

from typing import Optional, Any, List, Dict
from contextlib import contextmanager
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import SimpleConnectionPool

from app.config import get_settings


class DatabaseConnection:
    """Database connection manager with connection pooling."""

    def __init__(self, connection_string: str, min_conn: int = 1, max_conn: int = 10):
        """
        Initialize database connection pool.

        Args:
            connection_string: PostgreSQL connection string
            min_conn: Minimum number of connections in pool
            max_conn: Maximum number of connections in pool
        """
        self._connection_string = connection_string
        self._pool: Optional[SimpleConnectionPool] = None
        self._min_conn = min_conn
        self._max_conn = max_conn

    def initialize(self) -> None:
        """Initialize connection pool."""
        if self._pool is None:
            self._pool = SimpleConnectionPool(
                self._min_conn,
                self._max_conn,
                self._connection_string
            )

    def close(self) -> None:
        """Close all connections in pool."""
        if self._pool:
            self._pool.closeall()
            self._pool = None

    @contextmanager
    def get_connection(self):
        """
        Get database connection from pool.

        Yields:
            Database connection with RealDictCursor
        """
        if self._pool is None:
            raise RuntimeError("Database pool not initialized")

        conn = self._pool.getconn()
        try:
            yield conn
        finally:
            self._pool.putconn(conn)

    @contextmanager
    def get_cursor(self):
        """
        Get database cursor with automatic commit/rollback.

        Yields:
            Database cursor (RealDictCursor)
        """
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            try:
                yield cursor
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()


class DatabaseManager:
    """High-level database operations manager."""

    def __init__(self, db_connection: DatabaseConnection):
        """
        Initialize database manager.

        Args:
            db_connection: DatabaseConnection instance
        """
        self._db = db_connection

    def execute_query(
        self,
        query: str,
        params: Optional[tuple] = None,
        fetch_one: bool = False,
        fetch_all: bool = True
    ) -> Optional[Any]:
        """
        Execute a database query.

        Args:
            query: SQL query string
            params: Query parameters
            fetch_one: Fetch single result
            fetch_all: Fetch all results

        Returns:
            Query results or None
        """
        with self._db.get_cursor() as cursor:
            cursor.execute(query, params or ())

            if fetch_one:
                return cursor.fetchone()
            elif fetch_all:
                return cursor.fetchall()
            return None

    def execute_many(self, query: str, params_list: List[tuple]) -> None:
        """
        Execute query with multiple parameter sets.

        Args:
            query: SQL query string
            params_list: List of parameter tuples
        """
        with self._db.get_cursor() as cursor:
            cursor.executemany(query, params_list)

    def table_exists(self, table_name: str) -> bool:
        """
        Check if table exists in database.

        Args:
            table_name: Name of table to check

        Returns:
            True if table exists, False otherwise
        """
        query = """
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public'
                AND table_name = %s
            );
        """
        result = self.execute_query(query, (table_name,), fetch_one=True)
        return result['exists'] if result else False


# Global database connection instance
_db_connection: Optional[DatabaseConnection] = None


def get_db_connection() -> DatabaseConnection:
    """Get global database connection instance."""
    global _db_connection
    if _db_connection is None:
        settings = get_settings()
        _db_connection = DatabaseConnection(settings.database_url)
        _db_connection.initialize()
    return _db_connection


def get_db_manager() -> DatabaseManager:
    """Get database manager instance."""
    return DatabaseManager(get_db_connection())

