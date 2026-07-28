"""Business logic for curriculum entries, scoped to a school.

The weekly total per grade group is a cross-row rule (a SUM over the school's rows), so
it lives here rather than as a DB constraint.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.models import CurriculumEntry, GradeGroup, School, Subject
from scheduler.repositories.curriculum import CurriculumRepository
from scheduler.schemas.curriculum import CurriculumEntryCreate, CurriculumEntryUpdate
from scheduler.services.errors import BusinessRuleError, ConflictError, NotFoundError

WEEKLY_TOTAL = 40


class CurriculumService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.entries = CurriculumRepository(session)

    def create(self, school_id: int, data: CurriculumEntryCreate) -> CurriculumEntry:
        self._ensure_school(school_id)
        self._validate_refs(school_id, data.grade_group_id, data.subject_id)
        self._validate_hours(data.weekly_hours)
        self._ensure_unique(school_id, data.grade_group_id, data.subject_id)
        self._ensure_within_total(school_id, data.grade_group_id, data.weekly_hours)
        entry = self.entries.add(CurriculumEntry(school_id=school_id, **data.model_dump()))
        self.session.commit()
        self.session.refresh(entry)
        return entry

    def list(self, school_id: int) -> list[CurriculumEntry]:
        self._ensure_school(school_id)
        return self.entries.list(school_id)

    def get(self, school_id: int, entry_id: int) -> CurriculumEntry:
        entry = self.entries.get(school_id, entry_id)
        if entry is None:
            raise NotFoundError(f"CurriculumEntry {entry_id} not found")
        return entry

    def update(self, school_id: int, entry_id: int, data: CurriculumEntryUpdate) -> CurriculumEntry:
        entry = self.get(school_id, entry_id)
        changes = data.model_dump(exclude_unset=True)
        if "weekly_hours" in changes:
            hours = changes["weekly_hours"]
            self._validate_hours(hours)
            self._ensure_within_total(school_id, entry.grade_group_id, hours, exclude_id=entry.id)
            entry.weekly_hours = hours
        self.session.commit()
        self.session.refresh(entry)
        return entry

    def delete(self, school_id: int, entry_id: int) -> None:
        self.entries.delete(self.get(school_id, entry_id))
        self.session.commit()

    def _ensure_school(self, school_id: int) -> None:
        if self.session.get(School, school_id) is None:
            raise NotFoundError(f"School {school_id} not found")

    def _validate_refs(self, school_id: int, grade_group_id: int, subject_id: int) -> None:
        if self.session.get(GradeGroup, grade_group_id) is None:
            raise BusinessRuleError(f"GradeGroup {grade_group_id} does not exist")
        subject = self.session.scalar(
            select(Subject).where(Subject.id == subject_id, Subject.school_id == school_id)
        )
        if subject is None:
            raise BusinessRuleError(f"Subject {subject_id} does not exist in this school")

    def _validate_hours(self, weekly_hours: int) -> None:
        if weekly_hours <= 0:
            raise BusinessRuleError("weekly_hours must be positive")

    def _ensure_unique(self, school_id: int, grade_group_id: int, subject_id: int) -> None:
        if self.entries.get_by_group_subject(school_id, grade_group_id, subject_id) is not None:
            raise ConflictError("That subject is already in this grade group's curriculum")

    def _ensure_within_total(
        self, school_id: int, grade_group_id: int, weekly_hours: int, exclude_id: int | None = None
    ) -> None:
        current = self.entries.total_hours_for_group(
            school_id, grade_group_id, exclude_id=exclude_id
        )
        if current + weekly_hours > WEEKLY_TOTAL:
            raise BusinessRuleError(
                f"Weekly total for this grade group would be {current + weekly_hours}, "
                f"which exceeds {WEEKLY_TOTAL}"
            )
