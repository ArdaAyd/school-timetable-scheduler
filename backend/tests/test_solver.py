"""Tests for the naive solver. The validator is used as the oracle: whatever the solver
returns must pass validate() with zero violations."""

from scheduler.engine.solver import solve
from scheduler.engine.types import Course, Problem, SchoolClass, Teacher
from scheduler.engine.validator import validate


def test_solver_produces_a_valid_timetable():
    # 1 class, 4 subjects x 5 blocks = 20 blocks (a full week); one teacher per subject.
    courses = tuple(Course(subject_id=s, blocks=5) for s in (1, 2, 3, 4))
    school_class = SchoolClass(id=1, grade_group_id=1, courses=courses)
    teachers = tuple(
        Teacher(id=100 + s, subject_id=s, grade_group_id=1, max_blocks=12) for s in (1, 2, 3, 4)
    )
    problem = Problem(classes=(school_class,), teachers=teachers)

    solution = solve(problem)

    assert solution is not None
    assert validate(problem, solution) == []  # the independent judge agrees


def test_solver_returns_none_when_infeasible():
    # class needs subject 1, but there is no teacher for it -> unsolvable
    school_class = SchoolClass(id=1, grade_group_id=1, courses=(Course(1, 5),))
    problem = Problem(classes=(school_class,), teachers=())

    assert solve(problem) is None
