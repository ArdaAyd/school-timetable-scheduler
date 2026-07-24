"""Data access for Teacher — the only place that queries the teachers table."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.models import Teacher


class TeacherRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, teacher: Teacher) -> Teacher:
        self.session.add(teacher)
        self.session.flush()  # assign the primary key without committing yet
        return teacher

    def get(self, teacher_id: int) -> Teacher | None:
        return self.session.get(Teacher, teacher_id)

    def list(self) -> list[Teacher]:
        return list(self.session.scalars(select(Teacher)))

    def delete(self, teacher: Teacher) -> None:
        self.session.delete(teacher)
