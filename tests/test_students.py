"""
tests/test_students.py

Integration tests for all /students endpoints.

Covers:
  - Create (success, duplicate ID, duplicate email, invalid fields)
  - Read all (with pagination meta, search by course, mark range filter)
  - Read single (found, not found)
  - Update (partial update, not found, invalid field)
  - Delete (success, not found)
"""

import pytest
from tests.conftest import make_student_payload


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def post_student(client, overrides=None):
    """Helper: POST a student and return the response."""
    payload = make_student_payload(overrides)
    return client.post("/students", json=payload)


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------

class TestCreateStudent:
    def test_create_success(self, client):
        resp = post_student(client)
        assert resp.status_code == 201
        body = resp.get_json()
        assert body["success"] is True
        assert body["data"]["student_id"] == "STU001"
        assert body["data"]["full_name"] == "Alice Johnson"
        assert body["data"]["marks"] == 87.5
        assert "created_at" in body["data"]

    def test_create_duplicate_id(self, client):
        post_student(client)  # First insert
        resp = post_student(client)  # Duplicate
        assert resp.status_code == 409
        body = resp.get_json()
        assert body["success"] is False
        assert "already exists" in body["message"]

    def test_create_duplicate_email(self, client):
        post_student(client)
        resp = post_student(client, {"student_id": "STU002"})  # Same email
        assert resp.status_code == 409

    def test_create_marks_out_of_range(self, client):
        resp = post_student(client, {"marks": 150})
        assert resp.status_code == 422
        body = resp.get_json()
        assert "marks" in body["errors"]

    def test_create_attendance_out_of_range(self, client):
        resp = post_student(client, {"attendance": -5})
        assert resp.status_code == 422
        assert "attendance" in resp.get_json()["errors"]

    def test_create_invalid_email(self, client):
        resp = post_student(client, {"email": "not-an-email"})
        assert resp.status_code == 422
        assert "email" in resp.get_json()["errors"]

    def test_create_empty_full_name(self, client):
        resp = post_student(client, {"full_name": "   "})
        assert resp.status_code == 422
        assert "full_name" in resp.get_json()["errors"]

    def test_create_missing_required_field(self, client):
        payload = make_student_payload()
        del payload["course"]
        resp = client.post("/students", json=payload)
        assert resp.status_code == 422

    def test_create_no_json_body(self, client):
        resp = client.post("/students", data="not json", content_type="text/plain")
        assert resp.status_code == 400


# ---------------------------------------------------------------------------
# READ ALL
# ---------------------------------------------------------------------------

class TestGetAllStudents:
    def test_get_all_empty(self, client):
        resp = client.get("/students")
        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert body["data"] == []
        assert body["meta"]["total_records"] == 0

    def test_get_all_returns_students(self, client):
        post_student(client)
        post_student(client, {"student_id": "STU002", "email": "bob@example.com"})
        resp = client.get("/students")
        body = resp.get_json()
        assert body["meta"]["total_records"] == 2
        assert len(body["data"]) == 2

    def test_pagination_meta_present(self, client):
        post_student(client)
        resp = client.get("/students?page=1&per_page=5")
        meta = resp.get_json()["meta"]
        assert "page" in meta
        assert "total_pages" in meta
        assert "has_next" in meta
        assert "has_prev" in meta

    def test_search_by_course(self, client):
        post_student(client)
        post_student(client, {
            "student_id": "STU002",
            "email": "bob@example.com",
            "course": "Mathematics",
        })
        resp = client.get("/students?course=computer")
        body = resp.get_json()
        assert body["meta"]["total_records"] == 1
        assert body["data"][0]["course"] == "Computer Science"

    def test_filter_min_marks(self, client):
        post_student(client, {"marks": 45.0})
        post_student(client, {
            "student_id": "STU002", "email": "b@b.com", "marks": 80.0
        })
        resp = client.get("/students?min_marks=70")
        body = resp.get_json()
        assert body["meta"]["total_records"] == 1
        assert body["data"][0]["marks"] == 80.0

    def test_filter_max_marks(self, client):
        post_student(client, {"marks": 45.0})
        post_student(client, {
            "student_id": "STU002", "email": "b@b.com", "marks": 80.0
        })
        resp = client.get("/students?max_marks=60")
        body = resp.get_json()
        assert body["meta"]["total_records"] == 1
        assert body["data"][0]["marks"] == 45.0

    def test_sort_by_marks_desc(self, client):
        post_student(client, {"marks": 55.0})
        post_student(client, {
            "student_id": "STU002", "email": "b@b.com", "marks": 90.0
        })
        resp = client.get("/students?sort_by=marks&order=desc")
        data = resp.get_json()["data"]
        assert data[0]["marks"] == 90.0
        assert data[1]["marks"] == 55.0

    def test_invalid_sort_by(self, client):
        resp = client.get("/students?sort_by=invalid_column")
        assert resp.status_code == 422

    def test_invalid_per_page(self, client):
        resp = client.get("/students?per_page=200")
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# READ SINGLE
# ---------------------------------------------------------------------------

class TestGetStudentById:
    def test_get_existing_student(self, client):
        post_student(client)
        resp = client.get("/students/STU001")
        assert resp.status_code == 200
        body = resp.get_json()
        assert body["data"]["student_id"] == "STU001"

    def test_get_nonexistent_student(self, client):
        resp = client.get("/students/DOES_NOT_EXIST")
        assert resp.status_code == 404
        assert resp.get_json()["success"] is False


# ---------------------------------------------------------------------------
# UPDATE
# ---------------------------------------------------------------------------

class TestUpdateStudent:
    def test_update_marks(self, client):
        post_student(client)
        resp = client.put("/students/STU001", json={"marks": 99.0})
        assert resp.status_code == 200
        assert resp.get_json()["data"]["marks"] == 99.0

    def test_update_multiple_fields(self, client):
        post_student(client)
        resp = client.put(
            "/students/STU001",
            json={"course": "Data Science", "attendance": 75.0},
        )
        body = resp.get_json()
        assert body["data"]["course"] == "Data Science"
        assert body["data"]["attendance"] == 75.0

    def test_update_nonexistent_student(self, client):
        resp = client.put("/students/GHOST", json={"marks": 50})
        assert resp.status_code == 404

    def test_update_invalid_marks(self, client):
        post_student(client)
        resp = client.put("/students/STU001", json={"marks": 105})
        assert resp.status_code == 422
        assert "marks" in resp.get_json()["errors"]

    def test_update_no_fields(self, client):
        """Empty body is valid — returns current record unchanged."""
        post_student(client)
        resp = client.put("/students/STU001", json={})
        assert resp.status_code == 200

    def test_update_no_json_body(self, client):
        resp = client.put("/students/STU001", data="bad", content_type="text/plain")
        assert resp.status_code == 400


# ---------------------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------------------

class TestDeleteStudent:
    def test_delete_existing_student(self, client):
        post_student(client)
        resp = client.delete("/students/STU001")
        assert resp.status_code == 200
        assert resp.get_json()["success"] is True

        # Confirm it's gone
        resp2 = client.get("/students/STU001")
        assert resp2.status_code == 404

    def test_delete_nonexistent_student(self, client):
        resp = client.delete("/students/GHOST")
        assert resp.status_code == 404
        assert resp.get_json()["success"] is False
