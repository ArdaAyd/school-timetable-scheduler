"""Tests for the engine validator (pure functions, no DB)."""

from scheduler.engine.types import (
    Course,
    Placement,
    Problem,
    SchoolClass,
    Slot,
    Solution,
    Teacher,
)
from scheduler.engine.validator import (
    check_class_clashes,
    check_curriculum_hours,
    check_daily_subject_limit,
    check_full_week,
    check_single_teacher_per_course,
    check_teacher_clashes,
    check_teacher_kademe,
    check_teacher_load,
    check_teacher_subject,
    validate,
)


def _p(class_id: int, subject_id: int, teacher_id: int, day: int, block: int) -> Placement:
    return Placement(class_id, subject_id, teacher_id, Slot(day, block))


def test_no_class_clash_when_slots_differ():
    sol = Solution((_p(1, 10, 100, 0, 0), _p(1, 11, 101, 0, 1)))
    assert check_class_clashes(sol) == []


def test_class_clash_detected_regardless_of_teacher():
    # same class, same slot, different subjects AND teachers -> still a C4 clash
    sol = Solution((_p(1, 10, 100, 0, 0), _p(1, 11, 101, 0, 0)))
    violations = check_class_clashes(sol)
    assert len(violations) == 1
    assert violations[0].code == "C4"


def test_teacher_clash_detected():
    # same teacher, same slot, different classes -> C5 clash
    sol = Solution((_p(1, 10, 100, 0, 0), _p(2, 10, 100, 0, 0)))
    violations = check_teacher_clashes(sol)
    assert len(violations) == 1
    assert violations[0].code == "C5"


def test_same_teacher_different_slots_ok():
    sol = Solution((_p(1, 10, 100, 0, 0), _p(2, 10, 100, 0, 1)))
    assert check_teacher_clashes(sol) == []


def test_daily_subject_limit_violation():
    # class 1 has subject 10 twice on day 0 (blocks 0 and 2) -> C9
    sol = Solution((_p(1, 10, 100, 0, 0), _p(1, 10, 100, 0, 2)))
    violations = check_daily_subject_limit(sol)
    assert len(violations) == 1
    assert violations[0].code == "C9"


def test_same_subject_different_days_ok():
    sol = Solution((_p(1, 10, 100, 0, 0), _p(1, 10, 100, 1, 0)))
    assert check_daily_subject_limit(sol) == []


def test_different_classes_same_subject_same_day_ok():
    sol = Solution((_p(1, 10, 100, 0, 0), _p(2, 10, 101, 0, 2)))
    assert check_daily_subject_limit(sol) == []


def _problem(*classes: SchoolClass) -> Problem:
    return Problem(classes=classes, teachers=())


def test_curriculum_hours_satisfied():
    problem = _problem(SchoolClass(1, 1, (Course(10, 2),)))  # needs 2 blocks of subject 10
    sol = Solution((_p(1, 10, 100, 0, 0), _p(1, 10, 100, 1, 0)))
    assert check_curriculum_hours(problem, sol) == []


def test_curriculum_hours_short_by_one():
    problem = _problem(SchoolClass(1, 1, (Course(10, 2),)))
    sol = Solution((_p(1, 10, 100, 0, 0),))  # only 1 of the 2 required blocks
    violations = check_curriculum_hours(problem, sol)
    assert len(violations) == 1
    assert violations[0].code == "C2"


def test_curriculum_rejects_unknown_subject():
    problem = _problem(SchoolClass(1, 1, (Course(10, 2),)))
    sol = Solution((_p(1, 10, 100, 0, 0), _p(1, 10, 100, 1, 0), _p(1, 99, 100, 2, 0)))
    violations = check_curriculum_hours(problem, sol)
    assert any(v.code == "C2" for v in violations)


def _teacher(tid: int, subject_id: int, grade_group_id: int | None = None, max_blocks: int = 12):
    return Teacher(tid, subject_id, grade_group_id, max_blocks)


def test_c3_two_teachers_for_one_course():
    # same class + subject, two different teachers -> C3
    sol = Solution((_p(1, 10, 100, 0, 0), _p(1, 10, 101, 1, 0)))
    violations = check_single_teacher_per_course(sol)
    assert len(violations) == 1
    assert violations[0].code == "C3"


def test_c6_teacher_over_capacity():
    problem = Problem(classes=(), teachers=(_teacher(100, 10, max_blocks=1),))
    sol = Solution((_p(1, 10, 100, 0, 0), _p(2, 10, 100, 1, 0)))  # 2 blocks, cap 1
    violations = check_teacher_load(problem, sol)
    assert len(violations) == 1
    assert violations[0].code == "C6"


def test_c7_teacher_wrong_subject():
    problem = Problem(classes=(), teachers=(_teacher(100, 10),))  # teaches subject 10
    sol = Solution((_p(1, 99, 100, 0, 0),))  # but placed on subject 99
    violations = check_teacher_subject(problem, sol)
    assert len(violations) == 1
    assert violations[0].code == "C7"


def test_c7_unknown_teacher():
    problem = Problem(classes=(), teachers=())  # no teachers defined
    sol = Solution((_p(1, 10, 999, 0, 0),))  # references teacher 999
    violations = check_teacher_subject(problem, sol)
    assert len(violations) == 1
    assert violations[0].code == "C7"


def test_c8_core_teacher_wrong_kademe():
    problem = Problem(
        classes=(SchoolClass(1, 2, ()),),  # class in kademe 2
        teachers=(_teacher(100, 10, grade_group_id=1),),  # teacher locked to kademe 1
    )
    sol = Solution((_p(1, 10, 100, 0, 0),))
    violations = check_teacher_kademe(problem, sol)
    assert len(violations) == 1
    assert violations[0].code == "C8"


def test_c8_free_teacher_any_kademe_ok():
    problem = Problem(
        classes=(SchoolClass(1, 2, ()),),
        teachers=(_teacher(100, 10, grade_group_id=None),),  # FREE -> any kademe
    )
    sol = Solution((_p(1, 10, 100, 0, 0),))
    assert check_teacher_kademe(problem, sol) == []


def test_c1_class_not_full():
    problem = Problem(classes=(SchoolClass(1, 1, ()),), teachers=())
    sol = Solution((_p(1, 10, 100, 0, 0),))  # 1 block, expected 20
    violations = check_full_week(problem, sol)
    assert len(violations) == 1
    assert violations[0].code == "C1"


def test_validate_empty_is_valid():
    assert validate(Problem(classes=(), teachers=()), Solution(())) == []
