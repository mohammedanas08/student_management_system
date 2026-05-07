"""
tests/conftest.py

pytest fixtures shared across all test modules.

Strategy:
  - Uses the TestingConfig (separate DB: student_management_test)
  - Creates the test DB + table once per session
  - Truncates the students table before each test for isolation
"""

import os
import pytest
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

# Must set FLASK_ENV before importing app so TestingConfig is used
os.environ["FLASK_ENV"] = "testing"

from app import create_app
from app.config.settings import TestingConfig
from app.database.init_db import init_database


# ---------------------------------------------------------------------------
# Session-scoped: create app + test DB once
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def app():
    """Create the Flask test application (once per test session)."""
    config = TestingConfig()
    init_database(config)         # Creates DB + table if not present
    flask_app = create_app(config)
    flask_app.config["TESTING"] = True
    yield flask_app


@pytest.fixture(scope="session")
def client(app):
    """Flask test client (session-scoped)."""
    return app.test_client()


# ---------------------------------------------------------------------------
# Function-scoped: clean table before every test
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def clean_db():
    """Truncate students table before each test for full isolation."""
    config = TestingConfig()
    conn = mysql.connector.connect(
        host=config.MYSQL_HOST,
        port=config.MYSQL_PORT,
        user=config.MYSQL_USER,
        password=config.MYSQL_PASSWORD,
        database=config.MYSQL_DATABASE,
        use_pure=True,
    )
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students")
    conn.commit()
    cursor.close()
    conn.close()
    yield


# ---------------------------------------------------------------------------
# Reusable student payload factory
# ---------------------------------------------------------------------------

def make_student_payload(overrides: dict = None) -> dict:
    """Return a valid student payload, with optional field overrides."""
    base = {
        "student_id": "STU001",
        "full_name": "Alice Johnson",
        "course": "Computer Science",
        "marks": 87.5,
        "attendance": 92.0,
        "email": "alice@example.com",
        "phone_number": "+923001234567",
    }
    if overrides:
        base.update(overrides)
    return base
