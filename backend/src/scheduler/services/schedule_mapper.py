"""Map a school's database rows into the engine's Problem.

The engine speaks blocks, the database speaks hours (blocks = hours // HOURS_PER_BLOCK),
and a class's grade is resolved to its (global) grade group here. Only the given
school's data is read; grade groups are shared across schools.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.engine.types import HOURS_PER_BLOCK, Course, Problem
from scheduler.engine.types import SchoolClass as EngineClass
from scheduler.engine.types import Teacher as EngineTeacher
from scheduler.models import CurriculumEntry, GradeGroup, SchoolClass, Teacher


def build_problem(session: Session, school_id: int) -> Problem:
    groups = list(session.scalars(select(GradeGroup)))

    courses_by_group: dict[int, list[Course]] = {}
    for entry in session.scalars(
        select(CurriculumEntry).where(CurriculumEntry.school_id == school_id)
    ):
        courses_by_group.setdefault(entry.grade_group_id, []).append(
            Course(subject_id=entry.subject_id, blocks=entry.weekly_hours // HOURS_PER_BLOCK)
        )

    classes = tuple(
        EngineClass(
            id=sc.id,
            grade_group_id=_group_for_grade(groups, sc.grade).id,
            courses=tuple(courses_by_group.get(_group_for_grade(groups, sc.grade).id, [])),
        )
        for sc in session.scalars(select(SchoolClass).where(SchoolClass.school_id == school_id))
    )

    teachers = tuple(
        EngineTeacher(
            id=t.id,
            subject_id=t.subject_id,
            grade_group_id=t.grade_group_id,
            max_blocks=t.max_hours // HOURS_PER_BLOCK,
        )
        for t in session.scalars(select(Teacher).where(Teacher.school_id == school_id))
    )

    return Problem(classes=classes, teachers=teachers)


def _group_for_grade(groups: list[GradeGroup], grade: int) -> GradeGroup:
    for group in groups:
        if group.min_grade <= grade <= group.max_grade:
            return group
    raise ValueError(f"no grade group contains grade {grade}")
