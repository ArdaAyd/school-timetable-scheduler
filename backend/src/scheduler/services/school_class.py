"""Business logic for school classes: validation + uniqueness + orchestration."""

from sqlalchemy.orm import Session

from scheduler.models import SchoolClass
from scheduler.repositories.school_class import SchoolClassRepository
from scheduler.schemas.school_class import SchoolClassCreate, SchoolClassUpdate
from scheduler.services.errors import BusinessRuleError, ConflictError, NotFoundError

VALID_SECTIONS = {"A", "B", "C"}


class SchoolClassService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.classes = SchoolClassRepository(session)

    def create(self, data: SchoolClassCreate) -> SchoolClass:
        self._validate(data.grade, data.section)
        self._ensure_unique(data.grade, data.section)
        school_class = self.classes.add(SchoolClass(**data.model_dump()))
        self.session.commit()
        self.session.refresh(school_class)
        return school_class

    def list(self) -> list[SchoolClass]:
        return self.classes.list()

    def get(self, class_id: int) -> SchoolClass:
        school_class = self.classes.get(class_id)
        if school_class is None:
            raise NotFoundError(f"SchoolClass {class_id} not found")
        return school_class

    def update(self, class_id: int, data: SchoolClassUpdate) -> SchoolClass:
        school_class = self.get(class_id)
        changes = data.model_dump(exclude_unset=True)
        grade = changes.get("grade", school_class.grade)
        section = changes.get("section", school_class.section)
        self._validate(grade, section)
        self._ensure_unique(grade, section, exclude_id=school_class.id)
        for field, value in changes.items():
            setattr(school_class, field, value)
        self.session.commit()
        self.session.refresh(school_class)
        return school_class

    def delete(self, class_id: int) -> None:
        self.classes.delete(self.get(class_id))
        self.session.commit()

    def _validate(self, grade: int, section: str) -> None:
        if not 1 <= grade <= 12:
            raise BusinessRuleError("grade must be between 1 and 12")
        if section not in VALID_SECTIONS:
            raise BusinessRuleError("section must be one of A, B, C")

    def _ensure_unique(self, grade: int, section: str, exclude_id: int | None = None) -> None:
        existing = self.classes.get_by_grade_section(grade, section)
        if existing is not None and existing.id != exclude_id:
            raise ConflictError(f"Class {grade}-{section} already exists")
