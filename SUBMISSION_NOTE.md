# Submission Note

**Main files**
- `app/main.py` – FastAPI app, router registration
- `app/models.py` – User, Category and Expense models (categories and expenses belong to a user), `UTCDateTime` type (timezone-aware UTC)
- `app/schemas.py` – Pydantic validation (signup/login, amount > 0, timezone-aware `spent_at`)
- `app/security.py` – password hashing (argon2), JWT creation and `get_current_user`
- `app/dates.py` – converts filter dates to UTC and validates the date range
- `app/routers/` – auth (signup/login), categories, expenses, reports endpoints
- `alembic/versions/` – two migrations: tables creation, then users and user ownership
- `tests/` – 25 pytest tests (including auth and user isolation tests)

**Signup/login and per-user data**
Users sign up and log in to get a JWT token. The old API key was removed.
Every category and expense stores a user_id, and all queries filter by the
logged-in user, so each user's data is completely separate.

**One problem I fixed**
Filtering with a date that had no timezone (e.g. `?start=2026-12-01`) crashed with a 500 error, because the database type only accepts timezone-aware datetimes. I added `app/dates.py`, which treats such values as UTC and returns a 422 if `start` is after `end`, and added tests for both cases.