# Personal Expense Tracker API
A RESTful API built with **FastAPI** and **SQLite** to manage personal expenses, organize expense categories, and generate expense summary reports.

## 1. Project Overview
The Personal Expense Tracker API allows users to manage their daily expenses through RESTful endpoints. It provides category management, expense tracking, filtering, validation, user signup/login with JWT authentication, per-user data separation, and expense reporting.

## 2. Features
- Create, retrieve, update, and delete expenses.
- Create, retrieve, and delete expense categories.
- Associate expenses with categories.
- Validate expense amounts to prevent zero or negative values.
- Filter expenses by category and date range.
- Support pagination for expense listing.
- Generate expense summary reports.
- User signup and login using JWT token authentication.
- Each user has separate categories, expenses and reports.
- Store data locally using SQLite.
- Handle datetime values consistently using UTC.
- Validate request and response data using Pydantic.
- Automated testing using Pytest.

## 3. Technologies Used
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Alembic
- Pytest
- Uvicorn
- Python-dotenv
- PyJWT (JWT authentication)
- pwdlib with Argon2 (password hashing)

## 4. Project Structure

```
Personal_Expense_Tracker/
│
├── app/
│   ├── routers/
│   │   ├── auth.py
│   │   ├── categories.py
│   │   ├── expenses.py
│   │   └── reports.py
│   │
│   ├── dates.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
│
├── alembic/
│   └── versions/
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_categories.py
│   ├── test_expenses.py
│   ├── test_reports.py
│   └── test_user_isolation.py
│
├── data/
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
├── README.md
└── SUBMISSION_NOTE.md
```

## 5. Installation and Setup

### Step 1: Create a virtual environment

```bash
python -m venv .venv
```

### Step 2: Activate the virtual environment
Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### Step 3: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

### Step 4: Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure:

```env
DATABASE_URL=sqlite:///./data/expenses.db
JWT_SECRET_KEY=replace_with_a_long_random_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Set a long random `JWT_SECRET_KEY` in the `.env` file before running the application.

### Step 5: Run database migrations

```bash
alembic upgrade head
```

### Step 6: Start the application

```bash
python -m uvicorn app.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

## 6. API Documentation

FastAPI provides interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Alternative ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

## 7. API Endpoints
### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/signup` | Create a new account |
| POST | `/api/auth/login` | Login and receive an access token |

All other endpoints require a Bearer token and only return the logged-in user's own data.

### Categories

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/categories/` | Create a category |
| GET | `/api/categories/` | Retrieve categories |
| DELETE | `/api/categories/{category_id}` | Delete a category |

### Expenses

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/expenses/` | Create an expense |
| GET | `/api/expenses/` | Retrieve expenses |
| GET | `/api/expenses/{expense_id}` | Retrieve a specific expense |
| PATCH | `/api/expenses/{expense_id}` | Update an expense |
| DELETE | `/api/expenses/{expense_id}` | Delete an expense |

### Reports

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/reports/summary` | Generate an expense summary |

The summary endpoint accepts `start_date` and `end_date` query parameters and returns the grand total plus a per-category breakdown.

`GET /api/expenses/` accepts `category_id`, `start`, `end`, `skip` (default 0) and `limit` (default 10, max 100).

**Date notes**
- Dates in query strings may be date-only (`2026-12-01`) or full ISO datetimes. A value without a timezone is treated as UTC.
- A `+` in a timezone offset must be URL-encoded as `%2B` (or use `Z` for UTC), e.g. `2026-12-10T00:00:00Z`.
- If `start` is after `end`, the API returns `422`.
- `spent_at` in a request body must include a timezone.

**Example requests**

# signup
curl -X POST http://127.0.0.1:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "StrongPassword123"}'

# login (copy the access_token from the response)
curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "StrongPassword123"}'

# create a category
curl -X POST http://127.0.0.1:8000/api/categories/ \
  -H "Authorization: Bearer YOUR_TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Food"}'

# add an expense
curl -X POST http://127.0.0.1:8000/api/expenses/ \
  -H "Authorization: Bearer YOUR_TOKEN" -H "Content-Type: application/json" \
  -d '{"title": "Lunch", "amount": 500, "spent_at": "2026-12-10T13:00:00+05:00", "category_id": 1}'

# list expenses with filters
curl "http://127.0.0.1:8000/api/expenses/?category_id=1&start=2026-12-01&end=2026-12-31" \
  -H "Authorization: Bearer YOUR_TOKEN"

# summary report
curl "http://127.0.0.1:8000/api/reports/summary?start_date=2026-12-01&end_date=2026-12-31" \
  -H "Authorization: Bearer YOUR_TOKEN"

## 8. Authentication
## 8. Authentication
The API uses JWT (Bearer token) authentication. No API key is needed.

1. Create an account with `POST /api/auth/signup`.
2. Login with `POST /api/auth/login` to receive an access token.
3. Send the token in the header of every request:

​```text
Authorization: Bearer <access_token>
​```

Passwords are stored as argon2 hashes. Tokens expire after the time set in
`ACCESS_TOKEN_EXPIRE_MINUTES`. Every category, expense and report belongs to a
user, so each user can only see and change their own data.

Requests with a missing, invalid or expired token receive an HTTP 401 Unauthorized response.

## 9. Validation and Error Handling
The application uses Pydantic schemas and database constraints to validate incoming data.

Examples:

- Expense title cannot be empty.
- Expense amount must be greater than zero.
- Expense amount supports two decimal places.
- Datetime values must include timezone information.
- Expenses must reference an existing category.
- Categories linked to expenses cannot be deleted (409).
- Category names are unique, ignoring upper/lower case (409).

The API uses appropriate HTTP status codes, including:

- `200 OK`
- `201 Created`
- `204 No Content`
- `401 Unauthorized`
- `404 Not Found`
- `409 Conflict`
- `422 Unprocessable Entity`

## 10. Date and Time Handling

The application uses a custom SQLAlchemy `UTCDateTime` type.

- Timezone-aware input values are converted to UTC before storage.
- SQLite stores the normalized UTC datetime value.
- UTC timezone information is restored when values are retrieved.
- API responses return timezone-aware datetime values.

This approach ensures consistent datetime handling.

## 11. Database
The project uses SQLite for local data storage.

The database URL is configurable through the `DATABASE_URL` environment variable.

SQLAlchemy is used for database operations, while Alembic manages database schema migrations.

## 12. Running Tests
Run all automated tests:

```bash
python -m pytest -v
```

Run individual test files:

```bash
python -m pytest tests/test_categories.py -v
python -m pytest tests/test_expenses.py -v
python -m pytest tests/test_reports.py -v
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_user_isolation.py -v
```

## 13. Testing
The project includes automated tests for category management, expense management, validation, authentication, date filtering, timezone handling, and expense summary reporting.

---
**Project:** Personal Expense Tracker API  
**Framework:** FastAPI  
**Database:** SQLite  
**Testing:** Pytest
