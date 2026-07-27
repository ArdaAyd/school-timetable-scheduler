"""Naive backtracking solver (see ADR-0004, ADR-0002).

Places the timetable one 2-hour block at a time. After each placement it checks the
rules *incrementally* (cheap set lookups) and prunes dead ends; when a block has no
valid option it backtracks — undoes the last placement — and tries another. Complete
(finds a solution if one exists) but potentially slow; heuristics come later.
"""

from dataclasses import dataclass, field

from scheduler.engine.types import (
    BLOCKS_PER_DAY,
    DAYS,
    Placement,
    Problem,
    SchoolClass,
    Slot,
    Solution,
    Teacher,
)

# The fixed 5 x 4 grid of block-slots the solver chooses from.
ALL_SLOTS = tuple(Slot(day, block) for day in range(DAYS) for block in range(BLOCKS_PER_DAY))


@dataclass
class _State:
    """Mutable bookkeeping carried through the recursion and undone on backtrack."""

    placements: list[Placement] = field(default_factory=list)
    class_slots: dict[int, set[Slot]] = field(default_factory=dict)  # C4
    teacher_slots: dict[int, set[Slot]] = field(default_factory=dict)  # C5
    class_day_subjects: set[tuple[int, int, int]] = field(default_factory=set)  # C9
    course_teacher: dict[tuple[int, int], int] = field(default_factory=dict)  # C3
    teacher_load: dict[int, int] = field(default_factory=dict)  # C6


def solve(problem: Problem) -> Solution | None:
    """Return a valid timetable, or None if the problem is infeasible."""
    demands = _demands(problem)
    classes = {c.id: c for c in problem.classes}
    teachers = {t.id: t for t in problem.teachers}
    state = _State()
    if _backtrack(0, demands, problem, classes, teachers, state):
        return Solution(tuple(state.placements))
    return None


def _demands(problem: Problem) -> list[tuple[int, int]]:
    """Flat list of (class_id, subject_id), grouped by course, one entry per block."""
    demands: list[tuple[int, int]] = []
    for school_class in problem.classes:
        for course in school_class.courses:
            demands.extend([(school_class.id, course.subject_id)] * course.blocks)
    return demands


def _eligible_teachers(problem: Problem, subject_id: int, grade_group_id: int) -> list[Teacher]:
    """Teachers whose branch matches (C7) and whose kademe fits (C8)."""
    return [
        t
        for t in problem.teachers
        if t.subject_id == subject_id
        and (t.grade_group_id is None or t.grade_group_id == grade_group_id)
    ]


def _backtrack(
    index: int,
    demands: list[tuple[int, int]],
    problem: Problem,
    classes: dict[int, SchoolClass],
    teachers: dict[int, Teacher],
    state: _State,
) -> bool:
    if index == len(demands):
        return True  # base case: every block placed -> valid solution found

    class_id, subject_id = demands[index]
    school_class = classes[class_id]
    course = (class_id, subject_id)

    # C3: once a course has a teacher, every block reuses it; otherwise try each eligible one.
    if course in state.course_teacher:
        candidates = [teachers[state.course_teacher[course]]]
    else:
        candidates = _eligible_teachers(problem, subject_id, school_class.grade_group_id)

    for teacher in candidates:
        if state.teacher_load.get(teacher.id, 0) >= teacher.max_blocks:
            continue  # C6: teacher already full
        newly_assigned = course not in state.course_teacher

        for slot in ALL_SLOTS:
            if slot in state.class_slots.setdefault(class_id, set()):  # C4
                continue
            if slot in state.teacher_slots.setdefault(teacher.id, set()):  # C5
                continue
            if (class_id, subject_id, slot.day) in state.class_day_subjects:  # C9
                continue

            # ---- apply the decision ----
            state.placements.append(Placement(class_id, subject_id, teacher.id, slot))
            state.class_slots[class_id].add(slot)
            state.teacher_slots[teacher.id].add(slot)
            state.class_day_subjects.add((class_id, subject_id, slot.day))
            state.teacher_load[teacher.id] = state.teacher_load.get(teacher.id, 0) + 1
            if newly_assigned:
                state.course_teacher[course] = teacher.id

            if _backtrack(index + 1, demands, problem, classes, teachers, state):
                return True

            # ---- undo (backtrack): leave state exactly as we found it ----
            state.placements.pop()
            state.class_slots[class_id].discard(slot)
            state.teacher_slots[teacher.id].discard(slot)
            state.class_day_subjects.discard((class_id, subject_id, slot.day))
            state.teacher_load[teacher.id] -= 1
            if newly_assigned:
                del state.course_teacher[course]

    return False  # no option worked -> signal the caller to backtrack
