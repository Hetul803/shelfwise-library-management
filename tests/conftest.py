import sqlite3

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection: sqlite3.Connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def sample_records(client):
    category = client.post("/api/categories", json={"name": "Computer Science"}).json()
    book = client.post(
        "/api/books",
        json={
            "title": "Database System Concepts",
            "author": "Silberschatz, Korth and Sudarshan",
            "isbn": "9780078022159",
            "category_id": category["id"],
            "total_copies": 1,
        },
    ).json()
    member = client.post(
        "/api/members", json={"name": "Maya Johnson", "email": "maya@example.com"}
    ).json()
    return {"category": category, "book": book, "member": member}
