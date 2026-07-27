# engine

The scheduling core: pure, framework-independent constraint solving. Nothing here
imports FastAPI or SQLAlchemy — the engine takes plain Python data structures and
returns plain results, so it can be unit- and property-tested in isolation.

## Modules

- **`types.py`** — the data model: `Problem` (input), `Solution` (output), and the
  supporting `SchoolClass`, `Course`, `Teacher`, `Placement`, `Slot`, `Violation`.
  Time is modelled as `DAYS × BLOCKS_PER_DAY` 2-hour block-slots (see ADR-0004).
- **`validator.py`** — `validate(problem, solution)` returns the list of rule
  violations (empty means valid). Rules C1–C9 from ADR-0002; C10 holds by construction.
- **`solver.py`** — `solve(problem)` returns a valid `Solution`, or `None` if the
  instance is infeasible. Backtracking with value-ordering heuristics and randomized
  restarts (see ADR-0005).

## Design

The validator is the independent oracle: any solver output is checked against it, so
the two are developed and tested separately. Because the engine is decoupled from the
web and database layers, its tests need neither a running server nor a database.
