# School Timetable Scheduler

Automatic weekly timetable generator for a 36-class school (grades 1–12, three sections
each). Every class needs 40 lessons per week, placed under teacher constraints (one
branch, max 24h/week, no clashes) and placement constraints (a subject appears at most
2 consecutive hours per day). This is a constraint satisfaction problem — solving it is
the point of the project.

Internship PoC. Requirements, decisions and progress live in [`docs/`](docs/).

## Stack

Python 3.12 · FastAPI · PostgreSQL · SQLAlchemy 2.0 · Alembic · pytest · ruff · Docker Compose

Layered and decoupled: `api → services → repositories`, with a framework-independent
`engine` package for the solver.

## Prerequisites

- Docker (runs PostgreSQL)
- [uv](https://docs.astral.sh/uv/) (Python package manager)

## Quick start

```bash
# 1) start PostgreSQL
docker compose up -d --wait db

# 2) install dependencies
cd backend && uv sync --dev

# 3) create the schema
uv run alembic upgrade head

# 4) load a feasible dataset (2 grade groups, 9 subjects, 36 classes, 66 teachers)
uv run python -m scheduler.seed

# 5) run the API
uv run uvicorn scheduler.main:app --reload
```

Interactive API docs: <http://localhost:8000/docs>

## Frontend

A minimal Next.js 14 UI: a "Program Oluştur" button and a per-class timetable grid.

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000> (expects the API on port 8000). Set `NEXT_PUBLIC_API_URL`
to point elsewhere.

## API

| Resource | Notes |
| --- | --- |
| `/teachers` | single branch; CORE-subject teachers are locked to one grade group |
| `/school-classes` | grade 1–12 × section A/B/C, unique together |
| `/subjects` | unique name, `kind` is `CORE` or `FREE` |
| `/curriculum-entries` | `(grade group, subject) → weekly hours`; total per group ≤ 40 |

Error contract: `422` schema/type errors (Pydantic), `400` business-rule violations,
`404` missing entity, `409` uniqueness conflicts.

## Tests

```bash
cd backend && uv run pytest
```

Tests build their own disposable `scheduler_test` database from the models (no seed data)
and roll back after every test, so they never touch your dev database. Docker must be
running.

## Lint & format

```bash
cd backend && uv run ruff check . && uv run ruff format --check .
```

## Layout

```
backend/
  src/scheduler/
    main.py         FastAPI entrypoint + error handlers
    core/           settings, database session, declarative Base
    api/            routers (thin)
    services/       business rules, transactions
    repositories/   data access
    models/         SQLAlchemy ORM models
    schemas/        Pydantic request/response schemas
    engine/         scheduling solver (Sprint 2)
    seed.py         idempotent demo dataset
  alembic/          migrations
  tests/
docs/               requirements, user stories, ADRs, sprint log
```

## Docs

- [`docs/requirements/`](docs/requirements/) — original PoC brief
- [`docs/user-stories.md`](docs/user-stories.md)
- [`docs/adr/`](docs/adr/) — architecture decision records
- [`docs/sprint-log.md`](docs/sprint-log.md) — day-by-day progress
