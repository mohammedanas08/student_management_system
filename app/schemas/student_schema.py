"""
app/schemas/student_schema.py

Marshmallow schemas for request validation.

Schemas:
  StudentCreateSchema — validates POST /students body (all fields required)
  StudentUpdateSchema — validates PUT  /students/<id> body (all fields optional)
  StudentQuerySchema  — validates GET  /students query parameters
"""

import re
from marshmallow import Schema, fields, validates, ValidationError

# Basic email regex (RFC-5322 simplified)
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)

_ALLOWED_SORT_FIELDS = {"marks", "attendance", "full_name", "course", "created_at"}


# ---------------------------------------------------------------------------
# Create schema (POST)
# ---------------------------------------------------------------------------

class StudentCreateSchema(Schema):
    """Validates the request body for creating a new student."""

    student_id   = fields.Str(required=True)
    full_name    = fields.Str(required=True)
    course       = fields.Str(required=True)
    marks        = fields.Float(required=True)
    attendance   = fields.Float(required=True)
    email        = fields.Str(required=True)
    phone_number = fields.Str(required=True)

    @validates("student_id")
    def validate_student_id(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValidationError("student_id cannot be empty.")
        if len(value) > 50:
            raise ValidationError("student_id must be 50 characters or fewer.")
        return value

    @validates("full_name")
    def validate_full_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValidationError("full_name cannot be empty.")
        if len(value) > 255:
            raise ValidationError("full_name must be 255 characters or fewer.")
        return value

    @validates("course")
    def validate_course(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValidationError("course cannot be empty.")
        return value

    @validates("marks")
    def validate_marks(self, value: float) -> float:
        if not (0 <= value <= 100):
            raise ValidationError("marks must be between 0 and 100.")
        return value

    @validates("attendance")
    def validate_attendance(self, value: float) -> float:
        if not (0 <= value <= 100):
            raise ValidationError("attendance must be between 0 and 100.")
        return value

    @validates("email")
    def validate_email(self, value: str) -> str:
        value = value.strip().lower()
        if not _EMAIL_RE.match(value):
            raise ValidationError("Invalid email address.")
        return value

    @validates("phone_number")
    def validate_phone(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValidationError("phone_number cannot be empty.")
        if len(value) > 20:
            raise ValidationError("phone_number must be 20 characters or fewer.")
        return value


# ---------------------------------------------------------------------------
# Update schema (PUT) — all fields optional
# ---------------------------------------------------------------------------

class StudentUpdateSchema(Schema):
    """Validates the request body for updating an existing student.
    All fields are optional; only provided fields are validated and updated."""

    full_name    = fields.Str(load_default=None)
    course       = fields.Str(load_default=None)
    marks        = fields.Float(load_default=None)
    attendance   = fields.Float(load_default=None)
    email        = fields.Str(load_default=None)
    phone_number = fields.Str(load_default=None)

    @validates("full_name")
    def validate_full_name(self, value):
        if value is not None:
            value = value.strip()
            if not value:
                raise ValidationError("full_name cannot be empty.")
        return value

    @validates("marks")
    def validate_marks(self, value):
        if value is not None and not (0 <= value <= 100):
            raise ValidationError("marks must be between 0 and 100.")
        return value

    @validates("attendance")
    def validate_attendance(self, value):
        if value is not None and not (0 <= value <= 100):
            raise ValidationError("attendance must be between 0 and 100.")
        return value

    @validates("email")
    def validate_email(self, value):
        if value is not None:
            value = value.strip().lower()
            if not _EMAIL_RE.match(value):
                raise ValidationError("Invalid email address.")
        return value

    @validates("phone_number")
    def validate_phone(self, value):
        if value is not None:
            value = value.strip()
            if len(value) > 20:
                raise ValidationError("phone_number must be 20 characters or fewer.")
        return value


# ---------------------------------------------------------------------------
# Query-parameter schema (GET /students)
# ---------------------------------------------------------------------------

class StudentQuerySchema(Schema):
    """Validates and coerces query parameters for listing students."""

    course    = fields.Str(load_default=None)
    min_marks = fields.Float(load_default=None)
    max_marks = fields.Float(load_default=None)
    sort_by   = fields.Str(load_default="created_at")
    order     = fields.Str(load_default="asc")
    page      = fields.Int(load_default=1)
    per_page  = fields.Int(load_default=10)

    @validates("sort_by")
    def validate_sort_by(self, value: str) -> str:
        if value not in _ALLOWED_SORT_FIELDS:
            allowed = ", ".join(sorted(_ALLOWED_SORT_FIELDS))
            raise ValidationError(f"sort_by must be one of: {allowed}.")
        return value

    @validates("order")
    def validate_order(self, value: str) -> str:
        if value.lower() not in {"asc", "desc"}:
            raise ValidationError("order must be 'asc' or 'desc'.")
        return value.lower()

    @validates("page")
    def validate_page(self, value: int) -> int:
        if value < 1:
            raise ValidationError("page must be >= 1.")
        return value

    @validates("per_page")
    def validate_per_page(self, value: int) -> int:
        if not (1 <= value <= 100):
            raise ValidationError("per_page must be between 1 and 100.")
        return value
