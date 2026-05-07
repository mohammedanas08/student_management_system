"""
app/services/student_service.py

Business logic + raw MySQL queries for all student operations.

Design decisions:
  - No Flask request objects here — pure Python functions that accept dicts.
  - All SQL uses %s parameterised statements (SQL-injection safe).
  - sort_by and order are whitelisted before being interpolated into SQL.
  - Raises typed exceptions (StudentNotFoundError, DuplicateStudentError)
    so routes can map them to correct HTTP status codes cleanly.
"""

from typing import Optional

from mysql.connector import IntegrityError

from app.database.connection import get_connection, get_cursor
from app.models.student import Student
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Custom exceptions
# ---------------------------------------------------------------------------

class StudentNotFoundError(Exception):
    """Raised when a student_id does not exist in the database."""


class DuplicateStudentError(Exception):
    """Raised on duplicate student_id or email."""


# ---------------------------------------------------------------------------
# Whitelist for ORDER BY clause (prevents SQL injection via query params)
# ---------------------------------------------------------------------------

_ALLOWED_SORT = frozenset(
    {"marks", "attendance", "full_name", "course", "created_at", "student_id"}
)


# ---------------------------------------------------------------------------
# Service class
# ---------------------------------------------------------------------------

class StudentService:
    """Encapsulates all student CRUD and query logic."""

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------

    def create_student(self, data: dict) -> Student:
        """
        Insert a new student record into the database.

        Args:
            data: Validated dict from StudentCreateSchema.

        Returns:
            The newly created Student fetched fresh from the DB.

        Raises:
            DuplicateStudentError: If student_id or email already exists.
        """
        sql = """
            INSERT INTO students
                (student_id, full_name, course, marks, attendance, email, phone_number)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            data["student_id"],
            data["full_name"].strip(),
            data["course"].strip(),
            float(data["marks"]),
            float(data["attendance"]),
            data["email"].strip().lower(),
            data["phone_number"].strip(),
        )

        try:
            with get_connection() as conn:
                cur = get_cursor(conn)
                cur.execute(sql, params)
        except IntegrityError as exc:
            msg = str(exc)
            if "PRIMARY" in msg or "Duplicate entry" in msg:
                if "email" in msg.lower():
                    raise DuplicateStudentError(
                        f"Email '{data['email']}' is already registered."
                    ) from exc
                raise DuplicateStudentError(
                    f"Student with ID '{data['student_id']}' already exists."
                ) from exc
            raise

        logger.info("Student created: %s", data["student_id"])
        return self.get_student_by_id(data["student_id"])

    # ------------------------------------------------------------------
    # READ (list)
    # ------------------------------------------------------------------

    def get_all_students(
        self,
        course: Optional[str] = None,
        min_marks: Optional[float] = None,
        max_marks: Optional[float] = None,
        sort_by: str = "created_at",
        order: str = "asc",
        page: int = 1,
        per_page: int = 10,
    ) -> dict:
        """
        Fetch a paginated, optionally filtered and sorted list of students.

        Args:
            course:    Partial match on the course field (case-insensitive).
            min_marks: Lower bound for marks filter (inclusive).
            max_marks: Upper bound for marks filter (inclusive).
            sort_by:   Column to sort by (whitelisted).
            order:     'asc' or 'desc'.
            page:      Current page (1-indexed).
            per_page:  Records per page (1–100).

        Returns:
            dict with keys 'students' (list[dict]) and 'pagination' (dict).
        """
        # Build dynamic WHERE clause
        conditions: list[str] = []
        params: list = []

        if course:
            conditions.append("LOWER(course) LIKE %s")
            params.append(f"%{course.lower()}%")

        if min_marks is not None:
            conditions.append("marks >= %s")
            params.append(min_marks)

        if max_marks is not None:
            conditions.append("marks <= %s")
            params.append(max_marks)

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

        # Sanitise ORDER BY via whitelist
        safe_sort = sort_by if sort_by in _ALLOWED_SORT else "created_at"
        safe_order = "ASC" if order.lower() == "asc" else "DESC"

        count_sql = f"SELECT COUNT(*) AS total FROM students {where}"
        data_sql = f"""
            SELECT * FROM students
            {where}
            ORDER BY {safe_sort} {safe_order}
            LIMIT %s OFFSET %s
        """

        offset = (page - 1) * per_page

        with get_connection() as conn:
            cur = get_cursor(conn)

            # Total count (without LIMIT)
            cur.execute(count_sql, params)
            total: int = cur.fetchone()["total"]

            # Paginated rows
            cur.execute(data_sql, params + [per_page, offset])
            rows = cur.fetchall()

        students = [Student.from_db_row(row).to_dict() for row in rows]
        total_pages = max(1, (total + per_page - 1) // per_page)

        return {
            "students": students,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total_records": total,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1,
            },
        }

    # ------------------------------------------------------------------
    # READ (single)
    # ------------------------------------------------------------------

    def get_student_by_id(self, student_id: str) -> Student:
        """
        Fetch a single student by primary key.

        Args:
            student_id: The student's unique identifier.

        Returns:
            Student dataclass instance.

        Raises:
            StudentNotFoundError: If no record matches student_id.
        """
        sql = "SELECT * FROM students WHERE student_id = %s"

        with get_connection() as conn:
            cur = get_cursor(conn)
            cur.execute(sql, (student_id,))
            row = cur.fetchone()

        if not row:
            raise StudentNotFoundError(
                f"Student with ID '{student_id}' was not found."
            )

        return Student.from_db_row(row)

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------

    def update_student(self, student_id: str, data: dict) -> Student:
        """
        Partially update a student — only fields present (non-None) are changed.

        Args:
            student_id: Target student's ID.
            data:       Validated dict from StudentUpdateSchema.

        Returns:
            Updated Student instance.

        Raises:
            StudentNotFoundError:  If student_id does not exist.
            DuplicateStudentError: If new email conflicts with another record.
        """
        # Confirm existence first
        self.get_student_by_id(student_id)

        updatable = [
            "full_name", "course", "marks",
            "attendance", "email", "phone_number",
        ]

        set_parts: list[str] = []
        params: list = []

        for field in updatable:
            value = data.get(field)
            if value is None:
                continue

            set_parts.append(f"{field} = %s")

            # Normalise string fields
            if isinstance(value, str):
                value = value.strip()
                if field == "email":
                    value = value.lower()

            params.append(value)

        if not set_parts:
            logger.info("No fields to update for student %s", student_id)
            return self.get_student_by_id(student_id)

        params.append(student_id)
        sql = f"UPDATE students SET {', '.join(set_parts)} WHERE student_id = %s"

        try:
            with get_connection() as conn:
                cur = get_cursor(conn)
                cur.execute(sql, params)
        except IntegrityError as exc:
            if "email" in str(exc).lower():
                raise DuplicateStudentError(
                    "Email is already registered to another student."
                ) from exc
            raise

        logger.info("Student updated: %s", student_id)
        return self.get_student_by_id(student_id)

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------

    def delete_student(self, student_id: str) -> None:
        """
        Delete a student record permanently.

        Args:
            student_id: ID of the student to delete.

        Raises:
            StudentNotFoundError: If student_id does not exist.
        """
        # Confirm existence — raises StudentNotFoundError if missing
        self.get_student_by_id(student_id)

        sql = "DELETE FROM students WHERE student_id = %s"

        with get_connection() as conn:
            cur = get_cursor(conn)
            cur.execute(sql, (student_id,))

        logger.info("Student deleted: %s", student_id)


# ---------------------------------------------------------------------------
# Module-level singleton — imported by routes
# ---------------------------------------------------------------------------
student_service = StudentService()
