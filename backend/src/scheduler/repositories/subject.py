"""Data access for Subject — the only place that queries the subjects table."""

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

    def get(self, subject_id: int) -> Subject | None:
        return self.session.get(Subject, subject_id)

    def get_by_name(self, name: str) -> Subject | None:
        return self.session.scalar(select(Subject).where(Subject.name == name))

    def list(self) -> list[Subject]:
        return list(self.session.scalars(select(Subject)))

    def delete(self, subject: Subject) -> None:
        self.session.delete(subject)
