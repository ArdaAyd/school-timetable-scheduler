"""Business logic for schools."""

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from scheduler.models import (
    CurriculumEntry,
    Schedule,
    ScheduleEntry,
    School,
    SchoolClass,
    Subject,
    Teacher,
)
from scheduler.repositories.school import SchoolRepository
from scheduler.schemas.school import SchoolCreate
from scheduler.services.errors import BusinessRuleError, ConflictError, NotFoundError

EXAMPLE_SCHOOL_NAME = "Örnek Okul"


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
        school = self.get(school_id)
        if school.name == EXAMPLE_SCHOOL_NAME:
            raise BusinessRuleError("The example school cannot be deleted")
        self._delete_children(school_id)
        self.session.delete(school)
        self.session.commit()

    def _delete_children(self, school_id: int) -> None:
        """Remove everything the school owns, in foreign-key-safe order."""
        schedule_ids = list(
            self.session.scalars(select(Schedule.id).where(Schedule.school_id == school_id))
        )
        if schedule_ids:
            self.session.execute(
                delete(ScheduleEntry).where(ScheduleEntry.schedule_id.in_(schedule_ids))
            )
        self.session.execute(delete(Schedule).where(Schedule.school_id == school_id))
        self.session.execute(delete(Teacher).where(Teacher.school_id == school_id))
        self.session.execute(delete(CurriculumEntry).where(CurriculumEntry.school_id == school_id))
        self.session.execute(delete(SchoolClass).where(SchoolClass.school_id == school_id))
        self.session.execute(delete(Subject).where(Subject.school_id == school_id))
