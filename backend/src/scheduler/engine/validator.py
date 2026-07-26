"""Timetable validator: checks a Solution against the rules (C1-C10, see ADR-0002).

Returns a list of Violations (empty == valid) so callers learn *what* is wrong, not just
*that* something is wrong. This is the independent judge every solver is tested against.
"""

from collections import Counter, defaultdict
from collections.abc import Callable

from scheduler.engine.types import TOTAL_BLOCKS, Placement, Problem, Solution, Violation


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
    per_day = Counter((p.class_id, p.subject_id, p.slot.day) for p in solution.placements)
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


def check_single_teacher_per_course(solution: Solution) -> list[Violation]:
    """C3: every block of a (class, subject) is taught by the same single teacher."""
    teachers_per_course: dict[tuple[int, int], set[int]] = defaultdict(set)
    for p in solution.placements:
        teachers_per_course[(p.class_id, p.subject_id)].add(p.teacher_id)
    return [
        Violation(
            "C3",
            f"class {class_id} subject {subject_id} is taught by {len(teacher_ids)} teachers",
        )
        for (class_id, subject_id), teacher_ids in teachers_per_course.items()
        if len(teacher_ids) > 1
    ]


def check_teacher_load(problem: Problem, solution: Solution) -> list[Violation]:
    """C6: no teacher exceeds their weekly block capacity (max_hours // 2)."""
    teachers = {t.id: t for t in problem.teachers}
    load = Counter(p.teacher_id for p in solution.placements)
    return [
        Violation(
            "C6",
            f"teacher {tid} has {count} blocks, over the max of {teachers[tid].max_blocks}",
        )
        for tid, count in load.items()
        if tid in teachers and count > teachers[tid].max_blocks
    ]


def check_teacher_subject(problem: Problem, solution: Solution) -> list[Violation]:
    """C7: a teacher only teaches their own branch."""
    teachers = {t.id: t for t in problem.teachers}
    violations: list[Violation] = []
    for p in solution.placements:
        teacher = teachers.get(p.teacher_id)
        if teacher is None:
            violations.append(Violation("C7", f"teacher {p.teacher_id} does not exist"))
        elif teacher.subject_id != p.subject_id:
            violations.append(
                Violation(
                    "C7",
                    f"teacher {p.teacher_id} teaches subject {teacher.subject_id}, "
                    f"not {p.subject_id}",
                )
            )
    return violations


def check_teacher_kademe(problem: Problem, solution: Solution) -> list[Violation]:
    """C8: a CORE-subject teacher (grade_group_id set) only teaches their own kademe."""
    teachers = {t.id: t for t in problem.teachers}
    classes = {c.id: c for c in problem.classes}
    violations: list[Violation] = []
    for p in solution.placements:
        teacher = teachers.get(p.teacher_id)
        school_class = classes.get(p.class_id)
        if teacher is None or school_class is None:
            continue  # missing entities are reported by other checks (C7 etc.)
        if (
            teacher.grade_group_id is not None
            and teacher.grade_group_id != school_class.grade_group_id
        ):
            violations.append(
                Violation(
                    "C8",
                    f"teacher {p.teacher_id} (kademe {teacher.grade_group_id}) cannot teach "
                    f"class {p.class_id} (kademe {school_class.grade_group_id})",
                )
            )
    return violations


def check_full_week(problem: Problem, solution: Solution) -> list[Violation]:
    """C1: every class fills all TOTAL_BLOCKS block-slots (no gaps, no overfill)."""
    per_class = Counter(p.class_id for p in solution.placements)
    return [
        Violation(
            "C1",
            f"class {sc.id} has {per_class.get(sc.id, 0)} blocks, expected {TOTAL_BLOCKS}",
        )
        for sc in problem.classes
        if per_class.get(sc.id, 0) != TOTAL_BLOCKS
    ]


def validate(problem: Problem, solution: Solution) -> list[Violation]:
    """Run every rule and return all violations (empty list == a valid timetable)."""
    return [
        *check_full_week(problem, solution),  # C1
        *check_curriculum_hours(problem, solution),  # C2
        *check_single_teacher_per_course(solution),  # C3
        *check_class_clashes(solution),  # C4
        *check_teacher_clashes(solution),  # C5
        *check_teacher_load(problem, solution),  # C6
        *check_teacher_subject(problem, solution),  # C7
        *check_teacher_kademe(problem, solution),  # C8
        *check_daily_subject_limit(solution),  # C9
    ]
