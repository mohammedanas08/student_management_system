# Student Record Management API

A production-style REST API for managing student records, built with **Python 3**, **Flask**, and **MySQL** using raw SQL queries (no ORM).

---

## Features

- ✅ Full CRUD — Create, Read, Update, Delete students
- ✅ Search students by course (partial match)
- ✅ Filter students by marks range
- ✅ Sort by any field (marks, attendance, name, etc.)
- ✅ Pagination with metadata
- ✅ Input validation via Marshmallow schemas
- ✅ Standardised JSON response envelope
- ✅ Centralised error handling
- ✅ MySQL connection pooling
- ✅ Rotating file + console logger
- ✅ Swagger / OpenAPI UI at `/apidocs`
- ✅ CORS enabled
- ✅ Environment-based configuration (Dev / Test / Prod)
- ✅ pytest integration test suite (30+ tests)

---

## Tech Stack

| Layer        | Technology                    |
|--------------|-------------------------------|
| Framework    | Flask + Flask-Blueprint        |
| Database     | MySQL                         |
| DB Driver    | mysql-connector-python        |
| Queries      | Raw parameterised SQL         |
| Validation   | Marshmallow                   |
| API Docs     | Flasgger (Swagger/OpenAPI 2)  |
| CORS         | Flask-CORS                    |
| Config       | python-dotenv                 |
| Testing      | pytest + pytest-flask         |
| Logging      | Python logging (RotatingFile) |

---

## Project Structure

```
student_management_system/
│
├── app/
│   ├── __init__.py              # App factory
│   ├── config/
│   │   └── settings.py          # Dev / Test / Prod config classes
│   ├── database/
│   │   ├── connection.py        # MySQL connection pool + context manager
│   │   └── init_db.py           # DDL bootstrapper (CREATE TABLE)
│   ├── models/
│   │   └── student.py           # Student dataclass (no ORM)
│   ├── schemas/
│   │   └── student_schema.py    # Marshmallow input/query validation
│   ├── routes/
│   │   ├── student_routes.py    # /students endpoints
│   │   └── health_routes.py     # /health endpoint
│   ├── services/
│   │   └── student_service.py   # Business logic + raw SQL
│   └── utils/
│       ├── response.py          # JSON response helpers
│       ├── validators.py        # Email / range helpers
│       └── logger.py            # Logging setup
│
├── tests/
│   ├── conftest.py              # pytest fixtures
│   ├── test_students.py         # CRUD + filter/search tests
│   └── test_health.py           # Health endpoint test
│
├── logs/                        # Auto-created at runtime
├── .env                         # Your secrets (never commit this)
├── .env.example                 # Safe template
├── requirements.txt
├── run.py                       # Entry point
└── README.md
```

---

## Installation Guide

### Prerequisites

- Python 3.10+
- MySQL 8.0+ running locally
- `pip`

### 1. Clone / open the project

```bash
cd student_management_system
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
copy .env.example .env   # Windows
# or
cp .env.example .env     # macOS/Linux
```

Edit `.env` and fill in your MySQL credentials:

```env
FLASK_ENV=development
SECRET_KEY=replace-with-a-long-random-string

MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=student_management
MYSQL_TEST_DATABASE=student_management_test

DEBUG=True
LOG_LEVEL=DEBUG
```

### 5. Start the server

```bash
python run.py
```

The server starts on **http://localhost:5000**.  
The database and table are created automatically on first run.

---

## API Endpoints

| Method | Endpoint            | Description                          |
|--------|---------------------|--------------------------------------|
| GET    | `/health`           | Server + DB health check             |
| POST   | `/students`         | Create a new student                 |
| GET    | `/students`         | List all (search / filter / sort / paginate) |
| GET    | `/students/<id>`    | Get a single student by ID           |
| PUT    | `/students/<id>`    | Partially update a student           |
| DELETE | `/students/<id>`    | Delete a student                     |

### Swagger UI

Visit **http://localhost:5000/apidocs** after starting the server to explore and test all endpoints interactively.

---

## Query Parameters — GET /students

| Parameter  | Type   | Default      | Description                                   |
|------------|--------|--------------|-----------------------------------------------|
| `course`   | string | —            | Partial, case-insensitive course name match    |
| `min_marks`| float  | —            | Minimum marks (inclusive)                     |
| `max_marks`| float  | —            | Maximum marks (inclusive)                     |
| `sort_by`  | string | `created_at` | Sort field: `marks`, `attendance`, `full_name`, `course`, `created_at` |
| `order`    | string | `asc`        | `asc` or `desc`                               |
| `page`     | int    | `1`          | Page number (≥ 1)                             |
| `per_page` | int    | `10`         | Records per page (1–100)                      |

---

## Response Format

All responses follow this envelope:

**Success**
```json
{
  "success": true,
  "message": "Student created successfully.",
  "data": { ... }
}
```

**Success (list with pagination)**
```json
{
  "success": true,
  "message": "Students retrieved successfully.",
  "data": [ ... ],
  "meta": {
    "page": 1,
    "per_page": 10,
    "total_records": 42,
    "total_pages": 5,
    "has_next": true,
    "has_prev": false
  }
}
```

**Error / Validation**
```json
{
  "success": false,
  "message": "Validation failed.",
  "errors": {
    "marks": ["marks must be between 0 and 100."]
  }
}
```

---

## Example Requests (curl)

### Create a student
```bash
curl -X POST http://localhost:5000/students \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "STU001",
    "full_name": "Alice Johnson",
    "course": "Computer Science",
    "marks": 87.5,
    "attendance": 92.0,
    "email": "alice@example.com",
    "phone_number": "+923001234567"
  }'
```

### Get all students (search + sort + paginate)
```bash
curl "http://localhost:5000/students?course=computer&sort_by=marks&order=desc&page=1&per_page=5"
```

### Get student by ID
```bash
curl http://localhost:5000/students/STU001
```

### Update student
```bash
curl -X PUT http://localhost:5000/students/STU001 \
  -H "Content-Type: application/json" \
  -d '{"marks": 95.0, "attendance": 88.5}'
```

### Delete student
```bash
curl -X DELETE http://localhost:5000/students/STU001
```

### Health check
```bash
curl http://localhost:5000/health
```

---

## Running Tests

Ensure your `.env` has `MYSQL_TEST_DATABASE` set (tests use an isolated DB).

```bash
# Run all tests with verbose output
pytest tests/ -v

# Run only student tests
pytest tests/test_students.py -v

# Run with short traceback
pytest tests/ -v --tb=short
```

Expected output: **all tests pass** (30+ test cases).

---

## Switching from MySQL to PostgreSQL

Since the codebase uses raw SQL (standard ANSI SQL), only one file needs changes:

1. Install the PostgreSQL driver:
   ```bash
   pip install psycopg2-binary
   ```

2. Edit `app/database/connection.py`:
   - Replace `mysql.connector.pooling.MySQLConnectionPool` with a `psycopg2` connection pool (e.g. `psycopg2.pool.ThreadedConnectionPool`)

3. Update `.env` with PostgreSQL credentials (`PG_HOST`, `PG_PORT`, etc.)

4. All SQL queries in `student_service.py` remain **unchanged** — both MySQL and PostgreSQL use `%s` placeholders.

---

## Validation Rules

| Field          | Rule                                       |
|----------------|--------------------------------------------|
| `student_id`   | Required, unique, max 50 chars             |
| `full_name`    | Required, non-empty, max 255 chars         |
| `course`       | Required, non-empty                        |
| `marks`        | Required, float, 0–100                     |
| `attendance`   | Required, float, 0–100                     |
| `email`        | Required, valid format, unique             |
| `phone_number` | Required, max 20 chars                     |

---

## Logging

Logs are written to:
- **Console** — real-time output during development
- **`logs/app.log`** — rotating file (5 MB max, 3 backups kept)

Log format:
```
2026-05-06 15:00:00 | INFO     | app.services.student_service | Student created: STU001
```

Change verbosity via `.env`:
```
LOG_LEVEL=DEBUG   # DEBUG / INFO / WARNING / ERROR
```

---

## Future Improvements

- [ ] JWT Authentication (`flask-jwt-extended`)
- [ ] Rate limiting (`Flask-Limiter`)
- [ ] Docker + docker-compose support
- [ ] PostgreSQL migration
- [ ] Admin dashboard (Flask-Admin)
- [ ] Bulk import via CSV upload
- [ ] Email notifications on record changes
- [ ] OpenAPI 3.0 upgrade
