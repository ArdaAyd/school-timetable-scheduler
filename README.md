# School Timetable Scheduler

[![CI](https://github.com/ArdaAyd/school-timetable-scheduler/actions/workflows/ci.yml/badge.svg)](https://github.com/ArdaAyd/school-timetable-scheduler/actions/workflows/ci.yml)

Automatic weekly timetable generator for a 36-class school (grades 1–12, three sections
each). Every class needs 40 lessons per week, placed under teacher constraints (single
branch, ≤ 24 h/week, no clashes) and placement constraints (a subject sits in at most two
consecutive hours per day). Producing a valid timetable is a constraint satisfaction
problem, and solving it is the heart of the project.

A generated schedule for the whole school (720 two-hour blocks) is produced in about
10 ms and independently verified to satisfy every rule.

![A generated timetable for class 5-A](docs/screenshot.png)

## Features

- **Multiple schools** — each owns its teachers, subjects, classes and curriculum
- Full CRUD for every entity, with a consistent error contract
- One-click timetable generation, persisted and served over a REST API
- A pure, framework-independent scheduling engine (validator + backtracking solver)
- A Next.js UI: register schools, manage a school's data, and browse each class's grid
- DB-level integrity constraints and CI

## How it works

The week is modelled as 20 two-hour **block-slots** (5 days × 4 blocks). Because every
curriculum figure is even, each class's 20 blocks map one-to-one onto the 20 slots
(ADR-0004). The engine has two halves:

- a **validator** that reports exactly which rules a timetable breaks — the independent
  oracle every solver is tested against;
- a **solver** (backtracking with value-ordering heuristics and randomized restarts,
  ADR-0005) that assigns teachers and places blocks.

## Architecture

Layered and decoupled — `api → services → repositories` over the database, with a
separate `engine` package that knows nothing about the web or the database:

```
backend/src/scheduler/
  main.py         FastAPI app + error handlers
  core/           settings, database session, declarative Base
  api/            routers (thin)
  services/       business rules, transactions, DB↔engine mapping
  repositories/   data access
  models/         SQLAlchemy ORM models
  schemas/        Pydantic request/response schemas
  engine/         scheduling core (types, validator, solver)
  seed.py         demo dataset
frontend/         Next.js 14 UI
docs/             ADRs, user stories, requirements
```

## Tech stack

Python 3.12 · FastAPI · PostgreSQL · SQLAlchemy 2.0 · Alembic · pytest · ruff ·
Next.js 14 · TypeScript · Docker Compose · GitHub Actions

## Quick start

```bash
# 1) start PostgreSQL
docker compose up -d --wait db

# 2) backend
cd backend
uv sync --dev
uv run alembic upgrade head
uv run python -m scheduler.seed          # 2 grade groups, 9 subjects, 36 classes, 66 teachers
uv run uvicorn scheduler.main:app --reload

# 3) frontend (separate terminal)
cd frontend
npm install
npm run dev
```

- UI: <http://localhost:3000>
- API docs (Swagger): <http://localhost:8000/docs>

## API

Everything except the global grade bands is scoped to a school.

| Route | Notes |
| --- | --- |
| `/schools` | the tenant — school CRUD |
| `/grade-groups` | global grade bands (İlkokul, Orta+Lise) |
| `/schools/{id}/subjects` | unique name per school; `kind` is `CORE` or `FREE` |
| `/schools/{id}/school-classes` | grade 1–12 × section A/B/C |
| `/schools/{id}/teachers` | single branch; core-subject teachers locked to one grade band |
| `/schools/{id}/curriculum-entries` | `(grade band, subject) → weekly hours`; band total ≤ 40 |
| `/schools/{id}/schedules` | `POST` to generate; `GET /{id}` and `/{id}/entries` to read |

Error contract: `422` schema/type errors (Pydantic), `400` business-rule violations,
`404` missing entity, `409` uniqueness conflicts.

## Development

```bash
cd backend
uv run pytest                 # tests build a disposable database from the models
uv run ruff check . && uv run ruff format --check .
```

See [`backend/README.md`](backend/README.md) for backend internals.

## Documentation

- [`docs/adr/`](docs/adr/) — architecture decision records
- [`docs/user-stories.md`](docs/user-stories.md)
- [`docs/requirements/`](docs/requirements/) — the original brief
