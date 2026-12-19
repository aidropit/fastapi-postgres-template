"""Needs an empty PostgreSQL in TEST_DATABASE_URL; see the README."""

import os

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.database import database_url, make_engine
from app.main import app

GOOD = {"name": "Test Person", "email": "test@example.com", "message": "Hello"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_DATABASE_URL"])
    config = Config("alembic.ini")
    command.upgrade(config, "head")
    with TestClient(app) as client:
        yield client
    command.downgrade(config, "base")


def rows() -> list[tuple[str, str, str]]:
    engine = make_engine(database_url())
    with engine.connect() as connection:
        found = [tuple(row) for row in connection.execute(text("SELECT name, email, message FROM leads"))]
    engine.dispose()
    return found


def test_a_valid_form_is_stored_once(client):
    response = client.post("/leads", data=GOOD)
    assert response.status_code == 201
    assert rows() == [("Test Person", "test@example.com", "Hello")]


@pytest.mark.parametrize(
    "change",
    [
        {"name": "   "},
        {"name": "x" * 101},
        {"email": "not-an-email"},
        {"message": ""},
        {"message": "x" * 2001},
        {"message": "a\x00b"},
    ],
)
def test_invalid_input_is_refused_and_not_stored(client, change):
    response = client.post("/leads", data=GOOD | change)
    assert response.status_code == 422
    assert rows() == []


def test_an_oversized_body_is_refused(client):
    assert client.post("/leads", data=GOOD | {"message": "x" * 30_000}).status_code == 413
    assert rows() == []


def test_what_was_typed_comes_back_escaped(client):
    response = client.post("/leads", data=GOOD | {"email": "bad", "name": '"><script>alert(1)</script>'})
    assert response.status_code == 422
    assert "<script>" not in response.text


def test_a_database_failure_is_not_reported_as_success(client, caplog):
    engine = make_engine(database_url())
    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE leads RENAME TO leads_away"))
    try:
        response = client.post("/leads", data=GOOD)
    finally:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE leads_away RENAME TO leads"))
        engine.dispose()
    assert response.status_code == 503
    assert "was not saved" in response.text
    assert "test@example.com" not in caplog.text


def test_leads_cannot_be_read_from_outside(client):
    client.post("/leads", data=GOOD)
    assert client.get("/leads").status_code == 405


def test_without_a_database_the_app_runs_and_says_it_cannot_save(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.post("/leads", data=GOOD).status_code == 503
