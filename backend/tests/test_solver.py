"""Tests for the naive solver. The validator is used as the oracle: whatever the solver
returns must pass validate() with zero violations."""

from scheduler.engine.solver import solve
from scheduler.engine.types import TOTAL_BLOCKS, Course, Problem, SchoolClass, Teacher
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


def _full_scale_problem() -> Problem:
    """The real 36-class school (mirrors the seed): 720 blocks, 66 teachers."""
    ilk = (
        Course(1, 5),
        Course(2, 5),
        Course(3, 4),
        Course(5, 2),
        Course(6, 1),
        Course(7, 1),
        Course(8, 1),
        Course(9, 1),
    )
    orta = (
        Course(1, 5),
        Course(2, 5),
        Course(3, 4),
        Course(4, 2),
        Course(6, 1),
        Course(7, 1),
        Course(8, 1),
        Course(9, 1),
    )
    classes = []
    cid = 0
    for grade in range(1, 13):
        for _ in range(3):
            cid += 1
            classes.append(SchoolClass(cid, 1 if grade <= 4 else 2, ilk if grade <= 4 else orta))

    teachers = []
    tid = 0
    for count, subject_id, grade_group in (
        (6, 1, 1),
        (6, 2, 1),
        (4, 3, 1),
        (2, 5, 1),
        (12, 1, 2),
        (12, 2, 2),
        (8, 3, 2),
        (4, 4, 2),
        (3, 6, None),
        (3, 7, None),
        (3, 8, None),
        (3, 9, None),
    ):
        for _ in range(count):
            tid += 1
            teachers.append(Teacher(tid, subject_id, grade_group, max_blocks=12))

    return Problem(classes=tuple(classes), teachers=tuple(teachers))


def test_solver_scales_to_full_school():
    problem = _full_scale_problem()

    solution = solve(problem)

    assert solution is not None
    assert len(solution.placements) == 36 * TOTAL_BLOCKS  # 720
    assert validate(problem, solution) == []  # a full, rule-perfect timetable
