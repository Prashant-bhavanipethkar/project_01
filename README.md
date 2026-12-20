# Aadiyogi — The First Yogi

A small full-stack website about Aadiyogi.

- **Frontend:** HTML, CSS, JavaScript (`frontend/`)
- **API:** FastAPI (`backend/`)
- **Database:** PostgreSQL (`aadiyogi_db`)

## Project structure

```
backend/
  main.py       FastAPI app, API routes, serves the frontend
  database.py   DB connection (reads DATABASE_URL from .env)
  models.py     SQLAlchemy tables
  schemas.py    Request/response models and validation
  seed.py       Starter content inserted on first run
frontend/
  index.html
  css/style.css
  js/app.js
  images/       Photos (Wikimedia Commons, credited in the footer)
```

## Setup

1. Make sure PostgreSQL is running and the database exists:
   ```sql
   CREATE DATABASE aadiyogi_db;
   ```
2. Copy `.env.example` to `.env` and put in your Postgres password.
3. Install dependencies:
   ```
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Run the server (from the project root):
   ```
   uvicorn backend.main:app --reload
   ```
5. Open http://localhost:8000. Interactive API docs are at http://localhost:8000/docs.

Tables are created and filled with starter content automatically on first start.

## Tests & CI

Tests use a separate database, `aadiyogi_test_db`, so real data is never touched.

```
CREATE DATABASE aadiyogi_test_db;      -- one time, in psql
pip install -r requirements-dev.txt
ruff check .                           -- lint
pytest -v                              -- run tests
```

On every push and pull request to `main`, GitHub Actions (`.github/workflows/ci.yml`)
starts a throwaway Postgres, installs dependencies, checks the app imports, lints with ruff,
and runs the tests. Results appear in the repo's **Actions** tab.

## API endpoints

| Method | Path                     | Description                                   |
|--------|--------------------------|-----------------------------------------------|
| GET    | `/api/health`            | Server and database status                    |
| GET    | `/api/gallery`           | Gallery photos with credits                   |
| GET    | `/api/teachings`         | Core teachings                                |
| GET    | `/api/wisdom/random`     | A random wisdom line                          |
| GET    | `/api/reflections`       | Latest visitor reflections (`?limit=1–100`, default 20) |
| POST   | `/api/reflections`       | Add a reflection: `{"name": "...", "message": "..."}` (name ≤ 60, message ≤ 500 chars) |
