"""Backtracking solver (see ADR-0004, ADR-0002, ADR-0005).

Assigns teachers and places one 2-hour block at a time, checking the rules incrementally
and pruning dead ends. Blocks are taken in curriculum order (high-block subjects such as
Türkçe and Matematik first, the tight packing order); within that, two value-ordering
heuristics keep the search shallow — the least-loaded eligible teacher first, so the
exactly-sized pool spreads evenly, and the class's emptiest day first with random
tie-breaking. If an attempt exceeds its node budget it restarts with a fresh seed.
"""

import random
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

ALL_SLOTS = tuple(Slot(day, block) for day in range(DAYS) for block in range(BLOCKS_PER_DAY))


class _BudgetExceeded(Exception):
    """Raised when one attempt burns through its node budget, triggering a restart."""


@dataclass
class _State:
    """Mutable bookkeeping carried through the recursion and undone on backtrack."""

    rng: random.Random
    budget: int
    nodes: int = 0
    placements: list[Placement] = field(default_factory=list)
    class_slots: dict[int, set[Slot]] = field(default_factory=dict)  # C4
    teacher_slots: dict[int, set[Slot]] = field(default_factory=dict)  # C5
    class_day_subjects: set[tuple[int, int, int]] = field(default_factory=set)  # C9
    course_teacher: dict[tuple[int, int], int] = field(default_factory=dict)  # C3
    teacher_load: dict[int, int] = field(default_factory=dict)  # C6


def solve(problem: Problem, restarts: int = 60, budget: int = 60_000) -> Solution | None:
    """Return a valid timetable, or None if the problem is infeasible.

    Randomized restarts: each attempt keeps the heuristics but breaks ties randomly;
    if it burns through `budget` search nodes, we restart with a fresh random seed.
    """
    demands = _demands(problem)
    classes = {c.id: c for c in problem.classes}
    teachers = {t.id: t for t in problem.teachers}
    for attempt in range(restarts):
        state = _State(rng=random.Random(attempt), budget=budget)
        try:
            if _backtrack(0, demands, problem, classes, teachers, state):
                return Solution(tuple(state.placements))
            return None  # search finished without hitting the budget -> truly infeasible
        except _BudgetExceeded:
            continue  # unlucky ordering -> try again with a new seed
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
        return True  # every block placed -> valid solution

    state.nodes += 1
    if state.nodes > state.budget:
        raise _BudgetExceeded

    class_id, subject_id = demands[index]
    course = (class_id, subject_id)

    if course in state.course_teacher:  # C3: reuse the course's teacher
        candidates = [teachers[state.course_teacher[course]]]
    else:  # value ordering: least-loaded eligible teacher first, ties broken randomly
        candidates = sorted(
            _eligible_teachers(problem, subject_id, classes[class_id].grade_group_id),
            key=lambda t: (state.teacher_load.get(t.id, 0), state.rng.random()),
        )

    # value ordering for slots: fill the class's emptiest day first (balanced days pack better)
    day_fill: dict[int, int] = {}
    for taken in state.class_slots.setdefault(class_id, set()):
        day_fill[taken.day] = day_fill.get(taken.day, 0) + 1
    ordered_slots = sorted(ALL_SLOTS, key=lambda s: (day_fill.get(s.day, 0), state.rng.random()))

    for teacher in candidates:
        if state.teacher_load.get(teacher.id, 0) >= teacher.max_blocks:  # C6
            continue
        newly_assigned = course not in state.course_teacher

        for slot in ordered_slots:
            if slot in state.class_slots.setdefault(class_id, set()):  # C4
                continue
            if slot in state.teacher_slots.setdefault(teacher.id, set()):  # C5
                continue
            if (class_id, subject_id, slot.day) in state.class_day_subjects:  # C9
                continue

            # apply
            state.placements.append(Placement(class_id, subject_id, teacher.id, slot))
            state.class_slots[class_id].add(slot)
            state.teacher_slots[teacher.id].add(slot)
            state.class_day_subjects.add((class_id, subject_id, slot.day))
            state.teacher_load[teacher.id] = state.teacher_load.get(teacher.id, 0) + 1
            if newly_assigned:
                state.course_teacher[course] = teacher.id

            if _backtrack(index + 1, demands, problem, classes, teachers, state):
                return True

            # undo
            state.placements.pop()
            state.class_slots[class_id].discard(slot)
            state.teacher_slots[teacher.id].discard(slot)
            state.class_day_subjects.discard((class_id, subject_id, slot.day))
            state.teacher_load[teacher.id] -= 1
            if newly_assigned:
                del state.course_teacher[course]

    return False  # no option worked -> caller backtracks
