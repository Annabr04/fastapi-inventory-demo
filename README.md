# Inventory Demo API

A small local REST API built with FastAPI that demonstrates CRUD operations, SQLite persistence, and JWT authentication.

This is a portfolio demo, not a production inventory system. It uses a single in-memory demo user, SQLite, and no real customer or product data.

## Features

- Create, read, update, and delete inventory items
- Data stored in SQLite (survives process restarts when you use a file-backed URL)
- JWT authentication on write endpoints
- Interactive documentation at `/docs`
- Automated tests with pytest

## Tech Stack

- Python 3.11+
- FastAPI
- SQLModel (SQLAlchemy + Pydantic)
- SQLite
- JWT (python-jose)
- pytest

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```

Edit `.env` and set `INVENTORY_SECRET_KEY` and `INVENTORY_DEMO_PASSWORD` to local values. Do not commit `.env`.

If those variables are unset, the app still starts for local development: it generates an ephemeral signing key and a one-time demo password, and prints the password to stderr. Tokens and the generated password do not survive a restart.

## Run

```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Authentication

1. Set `INVENTORY_DEMO_USERNAME` (defaults to `demo`) and `INVENTORY_DEMO_PASSWORD` in your environment or `.env`.
2. POST form fields `username` and `password` to `/token` to receive a JWT.
3. Send the token as a Bearer token for POST, PUT, and DELETE requests.

## Tests

```bash
source .venv/bin/activate
pytest -v
```

Tests use a temporary SQLite database. They do not create or write `inventory.db` in the repository.

## Project Structure

- `app/main.py` — application code
- `tests/` — automated tests
- `requirements.txt` — runtime dependencies
- `requirements-dev.txt` — runtime plus pytest, httpx, and ruff
- `.env.example` — environment variable placeholders (copy to `.env`)

## License

MIT. See [LICENSE](LICENSE).
