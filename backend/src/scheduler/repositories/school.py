"""Data access for School."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.models import School


class SchoolRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, school: School) -> School:
        self.session.add(school)
        self.session.flush()
        return school

    def get(self, school_id: int) -> School | None:
        return self.session.get(School, school_id)

    def get_by_name(self, name: str) -> School | None:
        return self.session.scalar(select(School).where(School.name == name))

    def list(self) -> list[School]:
        return list(self.session.scalars(select(School).order_by(School.id)))

    def delete(self, school: School) -> None:
        self.session.delete(school)
