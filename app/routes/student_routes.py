"""
app/routes/student_routes.py

Blueprint: /students
Handles all CRUD and query endpoints for student records.

Route → Schema validation → Service call → Standardised JSON response.
No business logic lives here.
"""

from flask import Blueprint, request
from marshmallow import ValidationError

from app.schemas.student_schema import (
    StudentCreateSchema,
    StudentUpdateSchema,
    StudentQuerySchema,
)
from app.services.student_service import (
    student_service,
    StudentNotFoundError,
    DuplicateStudentError,
)
from app.utils.response import success_response, error_response
from app.utils.logger import get_logger

logger = get_logger(__name__)

students_bp = Blueprint("students", __name__)

# Schema singletons (instantiated once, reused per request)
_create_schema = StudentCreateSchema()
_update_schema = StudentUpdateSchema()
_query_schema  = StudentQuerySchema()


# ---------------------------------------------------------------------------
# POST /students — Create
# ---------------------------------------------------------------------------

@students_bp.post("/students")
def create_student():
    """
    Create a new student record.
    ---
    tags:
      - Students
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          required:
            - student_id
            - full_name
            - course
            - marks
            - attendance
            - email
            - phone_number
          properties:
            student_id:
              type: string
              example: "STU001"
            full_name:
              type: string
              example: "Alice Johnson"
            course:
              type: string
              example: "Computer Science"
            marks:
              type: number
              example: 87.5
            attendance:
              type: number
              example: 92.0
            email:
              type: string
              example: "alice@example.com"
            phone_number:
              type: string
              example: "+923001234567"
    responses:
      201:
        description: Student created successfully
      409:
        description: Duplicate student_id or email
      422:
        description: Validation error
    """
    body = request.get_json(silent=True)
    if not body:
        return error_response("Request body must be valid JSON.", status_code=400)

    try:
        validated = _create_schema.load(body)
    except ValidationError as exc:
        return error_response("Validation failed.", errors=exc.messages, status_code=422)

    try:
        student = student_service.create_student(validated)
    except DuplicateStudentError as exc:
        return error_response(str(exc), status_code=409)
    except Exception:
        logger.exception("Unexpected error creating student")
        return error_response("An internal error occurred.", status_code=500)

    return success_response(
        "Student created successfully.",
        data=student.to_dict(),
        status_code=201,
    )


# ---------------------------------------------------------------------------
# GET /students — List (search / filter / sort / paginate)
# ---------------------------------------------------------------------------

@students_bp.get("/students")
def get_all_students():
    """
    List all students with optional search, filter, sort and pagination.
    ---
    tags:
      - Students
    parameters:
      - in: query
        name: course
        type: string
        description: Filter by course name (partial match)
      - in: query
        name: min_marks
        type: number
        description: Minimum marks (inclusive)
      - in: query
        name: max_marks
        type: number
        description: Maximum marks (inclusive)
      - in: query
        name: sort_by
        type: string
        enum: [marks, attendance, full_name, course, created_at]
        default: created_at
      - in: query
        name: order
        type: string
        enum: [asc, desc]
        default: asc
      - in: query
        name: page
        type: integer
        default: 1
      - in: query
        name: per_page
        type: integer
        default: 10
    responses:
      200:
        description: Paginated list of students
      422:
        description: Invalid query parameters
    """
    try:
        query_params = _query_schema.load(request.args)
    except ValidationError as exc:
        return error_response(
            "Invalid query parameters.", errors=exc.messages, status_code=422
        )

    try:
        result = student_service.get_all_students(**query_params)
    except Exception:
        logger.exception("Unexpected error listing students")
        return error_response("An internal error occurred.", status_code=500)

    return success_response(
        "Students retrieved successfully.",
        data=result["students"],
        meta=result["pagination"],
    )


# ---------------------------------------------------------------------------
# GET /students/<id> — Read single
# ---------------------------------------------------------------------------

@students_bp.get("/students/<string:student_id>")
def get_student(student_id: str):
    """
    Retrieve a single student by ID.
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: string
        required: true
    responses:
      200:
        description: Student found
      404:
        description: Student not found
    """
    try:
        student = student_service.get_student_by_id(student_id)
    except StudentNotFoundError as exc:
        return error_response(str(exc), status_code=404)
    except Exception:
        logger.exception("Unexpected error fetching student %s", student_id)
        return error_response("An internal error occurred.", status_code=500)

    return success_response("Student retrieved successfully.", data=student.to_dict())


# ---------------------------------------------------------------------------
# PUT /students/<id> — Update (partial)
# ---------------------------------------------------------------------------

@students_bp.put("/students/<string:student_id>")
def update_student(student_id: str):
    """
    Update an existing student record (partial update supported).
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: string
        required: true
      - in: body
        name: body
        schema:
          properties:
            full_name:
              type: string
            course:
              type: string
            marks:
              type: number
            attendance:
              type: number
            email:
              type: string
            phone_number:
              type: string
    responses:
      200:
        description: Student updated successfully
      404:
        description: Student not found
      409:
        description: Email conflict
      422:
        description: Validation error
    """
    body = request.get_json(silent=True)
    if not body:
        return error_response("Request body must be valid JSON.", status_code=400)

    try:
        validated = _update_schema.load(body)
    except ValidationError as exc:
        return error_response("Validation failed.", errors=exc.messages, status_code=422)

    try:
        student = student_service.update_student(student_id, validated)
    except StudentNotFoundError as exc:
        return error_response(str(exc), status_code=404)
    except DuplicateStudentError as exc:
        return error_response(str(exc), status_code=409)
    except Exception:
        logger.exception("Unexpected error updating student %s", student_id)
        return error_response("An internal error occurred.", status_code=500)

    return success_response("Student updated successfully.", data=student.to_dict())


# ---------------------------------------------------------------------------
# DELETE /students/<id>
# ---------------------------------------------------------------------------

@students_bp.delete("/students/<string:student_id>")
def delete_student(student_id: str):
    """
    Delete a student record permanently.
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: string
        required: true
    responses:
      200:
        description: Student deleted successfully
      404:
        description: Student not found
    """
    try:
        student_service.delete_student(student_id)
    except StudentNotFoundError as exc:
        return error_response(str(exc), status_code=404)
    except Exception:
        logger.exception("Unexpected error deleting student %s", student_id)
        return error_response("An internal error occurred.", status_code=500)

    return success_response(
        f"Student '{student_id}' deleted successfully.",
        status_code=200,
    )
