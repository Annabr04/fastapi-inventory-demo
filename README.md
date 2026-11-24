# Inventory Demo API

A small REST API built with FastAPI that demonstrates CRUD operations, SQLite persistence, and JWT authentication.

## Features

- Create, read, update, and delete inventory items
- Data stored in SQLite (survives restarts)
- JWT-based authentication on write endpoints
- Automatic interactive documentation at `/docs`
- Automated tests with pytest

## Tech Stack

- Python
- FastAPI
- SQLModel (SQLAlchemy + Pydantic)
- SQLite
- JWT (python-jose)
- pytest

## How to Run

1. Install dependencies:
   ```
   pip install fastapi uvicorn sqlmodel python-jose[cryptography] passlib[bcrypt] python-multipart
   ```

2. Start the server:
   ```
   uvicorn app.main:app --reload
   ```

3. Open `http://127.0.0.1:8000/docs`

## Authentication

- Username: `demo`
- Password: `password123`
- Use the `/token` endpoint to receive a JWT
- Include the token as a Bearer token for POST, PUT, and DELETE requests

## Tests

```
pytest
```

## Project Structure

- `app/main.py` — application code
- `tests/test_main.py` — automated tests
- `inventory.db` — SQLite database (created automatically)
