"""
app/database/connection.py

MySQL connection pool manager.

Usage (inside any service or route):
    from app.database.connection import get_connection, get_cursor

    with get_connection() as conn:
        cursor = get_cursor(conn)
        cursor.execute("SELECT * FROM students WHERE student_id = %s", (sid,))
        row = cursor.fetchone()
"""

from contextlib import contextmanager
from typing import Generator

import mysql.connector
from mysql.connector import pooling, Error as MySQLError

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Module-level pool singleton — initialised by init_pool()
_pool: pooling.MySQLConnectionPool | None = None


def init_pool(config) -> None:
    """
    Create the MySQL connection pool from app config.
    Must be called once before the first request is served.

    Args:
        config: Any config class from app.config.settings.
    """
    global _pool

    pool_cfg = {
        "pool_name": "student_mgmt_pool",
        "pool_size": config.POOL_SIZE,
        "host": config.MYSQL_HOST,
        "port": config.MYSQL_PORT,
        "user": config.MYSQL_USER,
        "password": config.MYSQL_PASSWORD,
        "database": config.MYSQL_DATABASE,
        "autocommit": False,
        "charset": "utf8mb4",
        "collation": "utf8mb4_unicode_ci",
        "use_pure": True,
    }

    _pool = pooling.MySQLConnectionPool(**pool_cfg)
    logger.info(
        "MySQL pool ready — host=%s db=%s pool_size=%d",
        config.MYSQL_HOST,
        config.MYSQL_DATABASE,
        config.POOL_SIZE,
    )


@contextmanager
def get_connection() -> Generator:
    """
    Yield a pooled MySQL connection.

    - Commits automatically on clean exit.
    - Rolls back on any exception, then re-raises.
    - Always returns the connection to the pool via conn.close().
    """
    if _pool is None:
        raise RuntimeError(
            "Connection pool is not initialised. Call init_pool(config) first."
        )

    conn = _pool.get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()  # Returns the connection back to the pool


def get_cursor(conn, dictionary: bool = True):
    """
    Return a cursor from *conn*.

    Args:
        conn:       An active MySQL connection.
        dictionary: If True (default), rows are returned as dicts.

    Returns:
        mysql.connector cursor object.
    """
    return conn.cursor(dictionary=dictionary)
