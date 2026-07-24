"""Data access for SchoolClass — the only place that queries the school_classes table."""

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

    def get(self, class_id: int) -> SchoolClass | None:
        return self.session.get(SchoolClass, class_id)

    def get_by_grade_section(self, grade: int, section: str) -> SchoolClass | None:
        return self.session.scalar(
            select(SchoolClass).where(SchoolClass.grade == grade, SchoolClass.section == section)
        )

    def list(self) -> list[SchoolClass]:
        return list(self.session.scalars(select(SchoolClass)))

    def delete(self, school_class: SchoolClass) -> None:
        self.session.delete(school_class)
