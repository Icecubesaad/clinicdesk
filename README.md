# ClinicDesk

Synthetic appointment scheduler using FastAPI and SQLite. Supports create, list, detail, update, delete, validation, and `/health`.

## Local run

Python 3.12+: `python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && uvicorn main:app --reload`. Open `/docs`. `SQLITE_PATH` selects the database file (default `./data/clinicdesk.db`); run tests with `pytest -q`. The checked-in Dockerfile is intentionally faulty; see VERIFICATION.md. Test data is synthetic.
