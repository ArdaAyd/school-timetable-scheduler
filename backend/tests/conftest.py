"""Shared test fixtures.

Each test runs inside a transaction that is rolled back at the end, so tests are
isolated and never pollute the database (or each other). `join_transaction_mode=
"create_savepoint"` lets the code under test call `session.commit()` safely: the
commit lands on a savepoint while the outer transaction is still rolled back.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from scheduler.core.config import settings
from scheduler.core.db import get_db
from scheduler.main import app
from scheduler.models import GradeGroup, Subject, SubjectKind

engine = create_engine(settings.database_url)


@pytest.fixture
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    """A TestClient whose requests use the test transaction (via dependency override)."""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def core_subject(db_session):
    subject = Subject(name="TestCore", kind=SubjectKind.CORE)
    db_session.add(subject)
    db_session.flush()
    return subject


@pytest.fixture
def free_subject(db_session):
    subject = Subject(name="TestFree", kind=SubjectKind.FREE)
    db_session.add(subject)
    db_session.flush()
    return subject


@pytest.fixture
def grade_group(db_session):
    group = GradeGroup(name="TestKademe", min_grade=1, max_grade=4)
    db_session.add(group)
    db_session.flush()
    return group
