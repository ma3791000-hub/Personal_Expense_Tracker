# Submission Note

**Main files**
- `app/main.py` – FastAPI app, router registration
- `app/models.py` – Category and Expense models, `UTCDateTime` type (timezone-aware UTC)
- `app/schemas.py` – Pydantic validation (amount > 0, timezone-aware `spent_at`)
- `app/security.py` – `X-API-Key` check using the key from `.env`
- `app/dates.py` – converts filter dates to UTC and validates the date range
- `app/routers/` – categories, expenses, reports endpoints
- `alembic/versions/` – migration creating both tables
- `tests/` – 18 pytest tests

**One problem I fixed**
Filtering with a date that had no timezone (e.g. `?start=2026-12-01`) crashed with a 500 error, because the database type only accepts timezone-aware datetimes. I added `app/dates.py`, which treats such values as UTC and returns a 422 if `start` is after `end`, and added tests for both cases.
