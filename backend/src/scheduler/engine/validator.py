"""Timetable validator: checks a Solution against the rules (C1-C10, see ADR-0002).

Returns a list of Violations (empty == valid) so callers learn *what* is wrong, not just
*that* something is wrong. This is the independent judge every solver is tested against.
"""

from collections import Counter
from collections.abc import Callable

from scheduler.engine.types import Placement, Solution, Violation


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
