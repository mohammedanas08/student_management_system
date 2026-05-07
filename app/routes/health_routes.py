"""
app/routes/health_routes.py

Blueprint: GET /health
Returns server status and database connectivity check.
"""

from datetime import datetime, timezone

from flask import Blueprint

from app.database.connection import get_connection, get_cursor
from app.utils.response import success_response, error_response

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health_check():
    """
    Server health check.
    ---
    tags:
      - Health
    summary: Check server and database status
    responses:
      200:
        description: Server is healthy
        schema:
          properties:
            success:
              type: boolean
            message:
              type: string
            data:
              type: object
              properties:
                status:
                  type: string
                timestamp:
                  type: string
                database:
                  type: string
                version:
                  type: string
    """
    db_status = "connected"
    try:
        with get_connection() as conn:
            cur = get_cursor(conn)
            cur.execute("SELECT 1")
    except Exception as exc:
        db_status = f"error: {exc}"

    return success_response(
        message="Server is healthy",
        data={
            "status": "ok",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "database": db_status,
            "version": "1.0.0",
        },
    )
