"""Data access for Teacher, scoped to a school."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.models import Teacher


class TeacherRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, teacher: Teacher) -> Teacher:
        self.session.add(teacher)
        self.session.flush()
        return teacher

    def get(self, school_id: int, teacher_id: int) -> Teacher | None:
        return self.session.scalar(
            select(Teacher).where(Teacher.id == teacher_id, Teacher.school_id == school_id)
        )

    def list(self, school_id: int) -> list[Teacher]:
        return list(self.session.scalars(select(Teacher).where(Teacher.school_id == school_id)))

    def delete(self, teacher: Teacher) -> None:
        self.session.delete(teacher)
