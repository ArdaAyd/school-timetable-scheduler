"""Data access for Subject, scoped to a school."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.models import Subject


class SubjectRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, subject: Subject) -> Subject:
        self.session.add(subject)
        self.session.flush()
        return subject

    def get(self, school_id: int, subject_id: int) -> Subject | None:
        return self.session.scalar(
            select(Subject).where(Subject.id == subject_id, Subject.school_id == school_id)
        )

    def get_by_name(self, school_id: int, name: str) -> Subject | None:
        return self.session.scalar(
            select(Subject).where(Subject.school_id == school_id, Subject.name == name)
        )

    def list(self, school_id: int) -> list[Subject]:
        return list(self.session.scalars(select(Subject).where(Subject.school_id == school_id)))

    def delete(self, subject: Subject) -> None:
        self.session.delete(subject)
