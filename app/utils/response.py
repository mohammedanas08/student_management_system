"""
app/utils/response.py

Centralised JSON response helpers.

Every API response follows the same envelope:

  Success → {"success": true,  "message": "...", "data": {...}, "meta": {...}}
  Error   → {"success": false, "message": "...", "errors": {...}}
"""

from typing import Any, Optional
from flask import jsonify


def success_response(
    message: str,
    data: Any = None,
    status_code: int = 200,
    meta: Optional[dict] = None,
):
    """
    Build a standardised success response.

    Args:
        message:     Human-readable status message.
        data:        Payload (dict, list, or None).
        status_code: HTTP status code (default 200).
        meta:        Optional pagination / extra metadata dict.

    Returns:
        Flask (Response, int) tuple.
    """
    body: dict = {"success": True, "message": message}
    if data is not None:
        body["data"] = data
    if meta is not None:
        body["meta"] = meta
    return jsonify(body), status_code


def error_response(
    message: str,
    errors: Any = None,
    status_code: int = 400,
):
    """
    Build a standardised error response.

    Args:
        message:     Human-readable error summary.
        errors:      Detailed validation errors or None.
        status_code: HTTP status code (default 400).

    Returns:
        Flask (Response, int) tuple.
    """
    body: dict = {"success": False, "message": message}
    if errors is not None:
        body["errors"] = errors
    return jsonify(body), status_code
