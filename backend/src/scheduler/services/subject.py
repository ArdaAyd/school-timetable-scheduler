"""Business logic for subjects: unique name + orchestration."""

from sqlalchemy.orm import Session

from scheduler.models import Subject
from scheduler.repositories.subject import SubjectRepository
from scheduler.schemas.subject import SubjectCreate, SubjectUpdate
from scheduler.services.errors import ConflictError, NotFoundError


class SubjectService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.subjects = SubjectRepository(session)

    def create(self, data: SubjectCreate) -> Subject:
        self._ensure_unique_name(data.name)
        subject = self.subjects.add(Subject(**data.model_dump()))
        self.session.commit()
        self.session.refresh(subject)
        return subject

    def list(self) -> list[Subject]:
        return self.subjects.list()

    def get(self, subject_id: int) -> Subject:
        subject = self.subjects.get(subject_id)
        if subject is None:
            raise NotFoundError(f"Subject {subject_id} not found")
        return subject

    def update(self, subject_id: int, data: SubjectUpdate) -> Subject:
        subject = self.get(subject_id)
        changes = data.model_dump(exclude_unset=True)
        if "name" in changes:
            self._ensure_unique_name(changes["name"], exclude_id=subject.id)
        for field, value in changes.items():
            setattr(subject, field, value)
        self.session.commit()
        self.session.refresh(subject)
        return subject

    def delete(self, subject_id: int) -> None:
        self.subjects.delete(self.get(subject_id))
        self.session.commit()

    def _ensure_unique_name(self, name: str, exclude_id: int | None = None) -> None:
        existing = self.subjects.get_by_name(name)
        if existing is not None and existing.id != exclude_id:
            raise ConflictError(f"Subject '{name}' already exists")
