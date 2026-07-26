"""Tests for the engine validator (pure functions, no DB)."""

from scheduler.engine.types import Placement, Slot, Solution
from scheduler.engine.validator import (
    check_class_clashes,
    check_daily_subject_limit,
    check_teacher_clashes,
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
