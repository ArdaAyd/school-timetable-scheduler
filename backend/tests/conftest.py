"""Shared test fixtures.

Tests run against a dedicated, disposable database (`<db>_test`) built fresh from the
models — never the seeded dev database. That keeps tests deterministic and independent
of whatever data happens to be lying around. On top of that, each test runs in a
transaction that is rolled back, so tests never see each other's writes.
`join_transaction_mode="create_savepoint"` lets the code under test call
`session.commit()` safely: the commit lands on a savepoint while the outer transaction
is still rolled back.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

import scheduler.models  # noqa: F401  (register all models on Base.metadata)
from scheduler.core.config import settings
from scheduler.core.db import Base, get_db
from scheduler.main import app
from scheduler.models import GradeGroup, School, Subject, SubjectKind


def _test_url():
    url = make_url(settings.database_url)
    return url.set(database=f"{url.database}_test")


@pytest.fixture(scope="session")
def engine():
    """Create a fresh test database for the whole session, drop it at the end."""
    test_url = _test_url()
    admin_url = make_url(settings.database_url).set(database="postgres")

    # CREATE/DROP DATABASE cannot run inside a transaction -> AUTOCOMMIT.
    admin = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'DROP DATABASE IF EXISTS "{test_url.database}"'))
        conn.execute(text(f'CREATE DATABASE "{test_url.database}"'))

    engine = create_engine(test_url)
    Base.metadata.create_all(engine)  # build the schema from the models (no seed data)
    yield engine
    engine.dispose()

    with admin.connect() as conn:
        conn.execute(text(f'DROP DATABASE IF EXISTS "{test_url.database}"'))
    admin.dispose()


@pytest.fixture
def db_session(engine):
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
def school(db_session):
    school = School(name="Test School")
    db_session.add(school)
    db_session.flush()
    return school


@pytest.fixture
def core_subject(db_session, school):
    subject = Subject(school_id=school.id, name="TestCore", kind=SubjectKind.CORE)
    db_session.add(subject)
    db_session.flush()
    return subject


@pytest.fixture
def free_subject(db_session, school):
    subject = Subject(school_id=school.id, name="TestFree", kind=SubjectKind.FREE)
    db_session.add(subject)
    db_session.flush()
    return subject


@pytest.fixture
def grade_group(db_session):
    group = GradeGroup(name="TestKademe", min_grade=1, max_grade=4)
    db_session.add(group)
    db_session.flush()
    return group
