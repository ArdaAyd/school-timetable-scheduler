"""Timetable validator: checks a Solution against the rules (C1-C10, see ADR-0002).

Returns a list of Violations (empty == valid) so callers learn *what* is wrong, not just
*that* something is wrong. This is the independent judge every solver is tested against.
"""

from collections import Counter
from collections.abc import Callable

from scheduler.engine.types import Placement, Problem, Solution, Violation


def _slot_clashes(
    placements: tuple[Placement, ...],
    key: Callable[[Placement], int],
    code: str,
    label: str,
) -> list[Violation]:
    """Flag any (key, slot) occupied more than once — the shared shape of C4 and C5.

    We count how many placements share each (key, slot) pair; a count > 1 means that
    key (a class, or a teacher) is in two places at the same time.
    """
    occupied = Counter((key(p), p.slot) for p in placements)
    return [
        Violation(
            code,
            f"{label} {key_id} is double-booked on day {slot.day}, block {slot.block}",
        )
        for (key_id, slot), count in occupied.items()
        if count > 1
    ]


def check_class_clashes(solution: Solution) -> list[Violation]:
    """C4: a class attends at most one lesson per slot."""
    return _slot_clashes(solution.placements, lambda p: p.class_id, "C4", "class")


def check_teacher_clashes(solution: Solution) -> list[Violation]:
    """C5: a teacher teaches at most one class per slot."""
    return _slot_clashes(solution.placements, lambda p: p.teacher_id, "C5", "teacher")


def check_daily_subject_limit(solution: Solution) -> list[Violation]:
    """C9: a class gets at most one block of a given subject per day.

    Same "group, count, flag > 1" pattern as the clash checks — but we group by the
    *day* (`slot.day`), not the whole slot: two blocks of the same subject on the same
    day are a violation even though they sit in different slots.
    """
    per_day = Counter(
        (p.class_id, p.subject_id, p.slot.day) for p in solution.placements
    )
    return [
        Violation(
            "C9",
            f"class {class_id} has {count} blocks of subject {subject_id} on day {day}",
        )
        for (class_id, subject_id, day), count in per_day.items()
        if count > 1
    ]


def check_curriculum_hours(problem: Problem, solution: Solution) -> list[Violation]:
    """C2: each (class, subject) appears exactly as many blocks as the curriculum demands.

    Needs the Problem: the *expected* block count lives in the curriculum (input), not in
    the Solution (output). Also flags placements for a subject the class shouldn't have.
    """
    actual = Counter((p.class_id, p.subject_id) for p in solution.placements)
    expected_pairs: set[tuple[int, int]] = set()
    violations: list[Violation] = []

    for school_class in problem.classes:
        for course in school_class.courses:
            expected_pairs.add((school_class.id, course.subject_id))
            got = actual.get((school_class.id, course.subject_id), 0)
            if got != course.blocks:
                violations.append(
                    Violation(
                        "C2",
                        f"class {school_class.id} subject {course.subject_id}: "
                        f"expected {course.blocks} blocks, got {got}",
                    )
                )

    for (class_id, subject_id), count in actual.items():
        if (class_id, subject_id) not in expected_pairs:
            violations.append(
                Violation(
                    "C2",
                    f"class {class_id} has {count} blocks of subject {subject_id} "
                    f"which is not in its curriculum",
                )
            )

    return violations
