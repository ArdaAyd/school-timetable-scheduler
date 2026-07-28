"""Data access for SchoolClass, scoped to a school."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.models import SchoolClass


class SchoolClassRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, school_class: SchoolClass) -> SchoolClass:
        self.session.add(school_class)
        self.session.flush()
        return school_class

    def get(self, school_id: int, class_id: int) -> SchoolClass | None:
        return self.session.scalar(
            select(SchoolClass).where(
                SchoolClass.id == class_id, SchoolClass.school_id == school_id
            )
        )

    def get_by_grade_section(self, school_id: int, grade: int, section: str) -> SchoolClass | None:
        return self.session.scalar(
            select(SchoolClass).where(
                SchoolClass.school_id == school_id,
                SchoolClass.grade == grade,
                SchoolClass.section == section,
            )
        )

    def list(self, school_id: int) -> list[SchoolClass]:
        return list(
            self.session.scalars(select(SchoolClass).where(SchoolClass.school_id == school_id))
        )

    def delete(self, school_class: SchoolClass) -> None:
        self.session.delete(school_class)
