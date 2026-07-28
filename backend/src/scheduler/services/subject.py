"""Business logic for subjects, scoped to a school."""

from sqlalchemy.orm import Session

from scheduler.models import School, Subject
from scheduler.repositories.subject import SubjectRepository
from scheduler.schemas.subject import SubjectCreate, SubjectUpdate
from scheduler.services.errors import ConflictError, NotFoundError


class SubjectService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.subjects = SubjectRepository(session)

    def create(self, school_id: int, data: SubjectCreate) -> Subject:
        self._ensure_school(school_id)
        self._ensure_unique_name(school_id, data.name)
        subject = self.subjects.add(Subject(school_id=school_id, **data.model_dump()))
        self.session.commit()
        self.session.refresh(subject)
        return subject

    def list(self, school_id: int) -> list[Subject]:
        self._ensure_school(school_id)
        return self.subjects.list(school_id)

    def get(self, school_id: int, subject_id: int) -> Subject:
        subject = self.subjects.get(school_id, subject_id)
        if subject is None:
            raise NotFoundError(f"Subject {subject_id} not found")
        return subject

    def update(self, school_id: int, subject_id: int, data: SubjectUpdate) -> Subject:
        subject = self.get(school_id, subject_id)
        changes = data.model_dump(exclude_unset=True)
        if "name" in changes:
            self._ensure_unique_name(school_id, changes["name"], exclude_id=subject.id)
        for field, value in changes.items():
            setattr(subject, field, value)
        self.session.commit()
        self.session.refresh(subject)
        return subject

    def delete(self, school_id: int, subject_id: int) -> None:
        self.subjects.delete(self.get(school_id, subject_id))
        self.session.commit()

    def _ensure_school(self, school_id: int) -> None:
        if self.session.get(School, school_id) is None:
            raise NotFoundError(f"School {school_id} not found")

    def _ensure_unique_name(self, school_id: int, name: str, exclude_id: int | None = None) -> None:
        existing = self.subjects.get_by_name(school_id, name)
        if existing is not None and existing.id != exclude_id:
            raise ConflictError(f"Subject '{name}' already exists in this school")
