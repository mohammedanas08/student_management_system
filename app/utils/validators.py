"""
app/utils/validators.py

Lightweight validation helpers used outside of Marshmallow schemas
(e.g. quick checks inside service-layer logic).
"""

import re

# Basic RFC-5322–inspired email pattern
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)


def is_valid_email(email: str) -> bool:
    """Return True if *email* matches a standard email format."""
    return bool(_EMAIL_RE.match(email.strip()))


def is_in_range(value: float, min_val: float, max_val: float) -> bool:
    """Return True if *value* is within [min_val, max_val] inclusive."""
    return min_val <= value <= max_val
