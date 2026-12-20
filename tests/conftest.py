import os

# Point the app at a separate test database BEFORE the app is imported,
# so tests never touch real data in aadiyogi_db.
# CI sets TEST_DATABASE_URL; locally the default below is used.
os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/aadiyogi_test_db",
)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.database import engine
from backend.main import app


@pytest.fixture(scope="session")
def client():
    # Entering the context runs the app's startup: create tables + seed data
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def clean_reflections(client):
    """Start every test with an empty reflections table."""
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE reflections RESTART IDENTITY"))
    yield
