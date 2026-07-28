"""SQLAlchemy ORM models (see ADR-0003).

Importing this package registers every model on `Base.metadata`, which is what
Alembic `--autogenerate` compares against (see alembic/env.py). Every new model
module MUST be imported here, or autogenerate will not see its table.
"""

from scheduler.models.curriculum_entry import CurriculumEntry
from scheduler.models.grade_group import GradeGroup
from scheduler.models.schedule import Schedule, ScheduleStatus
from scheduler.models.schedule_entry import ScheduleEntry
from scheduler.models.school import School
from scheduler.models.school_class import SchoolClass
from scheduler.models.subject import Subject, SubjectKind
from scheduler.models.teacher import Teacher

__all__ = [
    "CurriculumEntry",
    "GradeGroup",
    "Schedule",
    "ScheduleEntry",
    "ScheduleStatus",
    "School",
    "SchoolClass",
    "Subject",
    "SubjectKind",
    "Teacher",
]
