"""Business logic for schools."""

from sqlalchemy.orm import Session

from scheduler.models import School
from scheduler.repositories.school import SchoolRepository
from scheduler.schemas.school import SchoolCreate
from scheduler.services.errors import ConflictError, NotFoundError


class SchoolService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.schools = SchoolRepository(session)

    def create(self, data: SchoolCreate) -> School:
        if self.schools.get_by_name(data.name) is not None:
            raise ConflictError(f"School '{data.name}' already exists")
        school = self.schools.add(School(name=data.name))
        self.session.commit()
        self.session.refresh(school)
        return school

    def list(self) -> list[School]:
        return self.schools.list()

    def get(self, school_id: int) -> School:
        school = self.schools.get(school_id)
        if school is None:
            raise NotFoundError(f"School {school_id} not found")
        return school

    def delete(self, school_id: int) -> None:
        self.schools.delete(self.get(school_id))
        self.session.commit()
