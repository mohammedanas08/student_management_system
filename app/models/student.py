"""
app/models/student.py

Pure Python dataclass representing a student record.
No ORM — this is a data-transfer object that mirrors the MySQL row.

Responsibilities:
  - Type-safe field definitions
  - from_db_row()  — build from a MySQL dict cursor row
  - to_dict()      — serialise to a JSON-safe dictionary
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional


@dataclass
class Student:
    """Represents a single student record."""

    student_id: str
    full_name: str
    course: str
    marks: float
    attendance: float
    email: str
    phone_number: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    # ------------------------------------------------------------------
    # Factory
    # ------------------------------------------------------------------

    @classmethod
    def from_db_row(cls, row: dict) -> "Student":
        """
        Construct a Student from a MySQL dict-cursor row.

        Args:
            row: Dictionary returned by cursor.fetchone() / fetchall()
                 when dictionary=True.

        Returns:
            Student instance.
        """
        return cls(
            student_id=row["student_id"],
            full_name=row["full_name"],
            course=row["course"],
            marks=float(row["marks"]),
            attendance=float(row["attendance"]),
            email=row["email"],
            phone_number=row["phone_number"],
            created_at=row.get("created_at"),   # datetime | None
            updated_at=row.get("updated_at"),   # datetime | None
        )

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """
        Serialise the student to a JSON-safe dictionary.
        Datetime fields are converted to ISO-8601 strings.
        """
        return {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "course": self.course,
            "marks": self.marks,
            "attendance": self.attendance,
            "email": self.email,
            "phone_number": self.phone_number,
            "created_at": (
                self.created_at.isoformat() if self.created_at else None
            ),
            "updated_at": (
                self.updated_at.isoformat() if self.updated_at else None
            ),
        }
