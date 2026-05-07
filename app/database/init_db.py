"""
app/database/init_db.py

Database and table bootstrapping.

Connects WITHOUT selecting a database first, creates the database
(if it doesn't exist), then creates the students table.

Called once at startup from run.py.
"""

import mysql.connector
from mysql.connector import Error as MySQLError

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Raw DDL — no ORM, no migrations tool needed
_CREATE_DB_SQL = (
    "CREATE DATABASE IF NOT EXISTS `{db_name}` "
    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
)

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS students (
    student_id   VARCHAR(50)    NOT NULL,
    full_name    VARCHAR(255)   NOT NULL,
    course       VARCHAR(255)   NOT NULL,
    marks        DECIMAL(5,2)   NOT NULL,
    attendance   DECIMAL(5,2)   NOT NULL,
    email        VARCHAR(255)   NOT NULL,
    phone_number VARCHAR(20)    NOT NULL,
    created_at   DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP
                               ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id),
    UNIQUE KEY uq_students_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""


def init_database(config) -> None:
    """
    Create the target database and students table if they don't already exist.

    Args:
        config: Any config class from app.config.settings.

    Raises:
        MySQLError: If the connection or DDL execution fails.
    """
    conn = None
    cursor = None
    try:
        # Connect without a database so we can CREATE DATABASE
        conn = mysql.connector.connect(
            host=config.MYSQL_HOST,
            port=config.MYSQL_PORT,
            user=config.MYSQL_USER,
            password=config.MYSQL_PASSWORD,
            use_pure=True,
        )
        cursor = conn.cursor()

        db_name = config.MYSQL_DATABASE
        cursor.execute(_CREATE_DB_SQL.format(db_name=db_name))
        cursor.execute(f"USE `{db_name}`;")
        cursor.execute(_CREATE_TABLE_SQL)
        conn.commit()

        logger.info(
            "Database '%s' and table 'students' are ready.", db_name
        )
    except MySQLError as exc:
        logger.error("Database initialisation failed: %s", exc)
        raise
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
