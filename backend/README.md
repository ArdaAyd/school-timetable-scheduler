# Backend

FastAPI service plus the scheduling engine. Python 3.12, managed with
[uv](https://docs.astral.sh/uv/).

## Layout

```
src/scheduler/
  main.py         app wiring + domain-error → HTTP handlers
  core/           config (pydantic-settings), db (engine/session/Base)
  api/            routers — thin, delegate to services
  services/       business rules, transactions, DB↔engine mapping, errors
  repositories/   the only place that queries the database
  models/         SQLAlchemy 2.0 ORM models
  schemas/        Pydantic request/response models
  engine/         pure solver core (no web/DB imports) — see engine/README.md
  seed.py         idempotent demo dataset
alembic/          migrations
tests/
```

Dependencies flow one way: `api → services → repositories → db`. The `engine` is
independent of all of it, so it can be tested without a server or database.

## Setup

```bash
uv sync --dev
uv run alembic upgrade head       # against the DB in docker-compose (port 5432)
uv run python -m scheduler.seed
uv run uvicorn scheduler.main:app --reload
```

Configuration comes from environment variables (`DATABASE_URL`); see `.env.example`.

## Tests

```bash
uv run pytest
```

Each run creates a throwaway `<db>_test` database from the models and wraps every test
in a transaction that is rolled back, so tests are isolated and never touch dev data.
Engine tests are pure and need no database. A Postgres instance must be reachable.

## Quality

```bash
uv run ruff check .
uv run ruff format --check .
```

Both run in CI (`.github/workflows/ci.yml`) alongside the test suite and a coverage gate.

## Migrations

```bash
uv run alembic revision --autogenerate -m "message"   # after changing a model
uv run alembic upgrade head
```
