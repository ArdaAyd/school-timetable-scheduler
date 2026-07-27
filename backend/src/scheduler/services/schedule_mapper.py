"""Map database rows into the engine's Problem.

The engine speaks blocks, the database speaks hours; this is where the two meet
(hours // HOURS_PER_BLOCK) and where a class's grade is resolved to its grade group.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.engine.types import HOURS_PER_BLOCK, Course, Problem
from scheduler.engine.types import SchoolClass as EngineClass
from scheduler.engine.types import Teacher as EngineTeacher
from scheduler.models import CurriculumEntry, GradeGroup, SchoolClass, Teacher


def build_problem(session: Session) -> Problem:
    groups = list(session.scalars(select(GradeGroup)))

    # curriculum -> engine Courses, grouped by grade group
    courses_by_group: dict[int, list[Course]] = {}
    for entry in session.scalars(select(CurriculumEntry)):
        courses_by_group.setdefault(entry.grade_group_id, []).append(
            Course(subject_id=entry.subject_id, blocks=entry.weekly_hours // HOURS_PER_BLOCK)
        )

    classes = tuple(
        EngineClass(
            id=sc.id,
            grade_group_id=_group_for_grade(groups, sc.grade).id,
            courses=tuple(courses_by_group.get(_group_for_grade(groups, sc.grade).id, [])),
        )
        for sc in session.scalars(select(SchoolClass))
    )

    teachers = tuple(
        EngineTeacher(
            id=t.id,
            subject_id=t.subject_id,
            grade_group_id=t.grade_group_id,
            max_blocks=t.max_hours // HOURS_PER_BLOCK,
        )
        for t in session.scalars(select(Teacher))
    )

    return Problem(classes=classes, teachers=teachers)


def _group_for_grade(groups: list[GradeGroup], grade: int) -> GradeGroup:
    for group in groups:
        if group.min_grade <= grade <= group.max_grade:
            return group
    raise ValueError(f"no grade group contains grade {grade}")
