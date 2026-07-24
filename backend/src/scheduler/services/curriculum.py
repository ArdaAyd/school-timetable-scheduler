"""Business logic for curriculum entries.

Notable: the weekly total per grade group is a *cross-row* rule — it depends on the
other rows of the same grade group, so it cannot be expressed as a single DB
CHECK/UNIQUE. That is exactly the kind of rule that belongs in the service layer.
"""

from sqlalchemy.orm import Session

from scheduler.models import CurriculumEntry, GradeGroup, Subject
from scheduler.repositories.curriculum import CurriculumRepository
from scheduler.schemas.curriculum import CurriculumEntryCreate, CurriculumEntryUpdate
from scheduler.services.errors import BusinessRuleError, ConflictError, NotFoundError

WEEKLY_TOTAL = 40


class CurriculumService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.entries = CurriculumRepository(session)

    def create(self, data: CurriculumEntryCreate) -> CurriculumEntry:
        self._validate_refs(data.grade_group_id, data.subject_id)
        self._validate_hours(data.weekly_hours)
        self._ensure_unique(data.grade_group_id, data.subject_id)
        self._ensure_within_total(data.grade_group_id, data.weekly_hours)
        entry = self.entries.add(CurriculumEntry(**data.model_dump()))
        self.session.commit()
        self.session.refresh(entry)
        return entry

    def list(self) -> list[CurriculumEntry]:
        return self.entries.list()

    def get(self, entry_id: int) -> CurriculumEntry:
        entry = self.entries.get(entry_id)
        if entry is None:
            raise NotFoundError(f"CurriculumEntry {entry_id} not found")
        return entry

    def update(self, entry_id: int, data: CurriculumEntryUpdate) -> CurriculumEntry:
        entry = self.get(entry_id)
        changes = data.model_dump(exclude_unset=True)
        if "weekly_hours" in changes:
            hours = changes["weekly_hours"]
            self._validate_hours(hours)
            # Exclude this row from the sum: we are replacing its contribution.
            self._ensure_within_total(entry.grade_group_id, hours, exclude_id=entry.id)
            entry.weekly_hours = hours
        self.session.commit()
        self.session.refresh(entry)
        return entry

    def delete(self, entry_id: int) -> None:
        self.entries.delete(self.get(entry_id))
        self.session.commit()

    def _validate_refs(self, grade_group_id: int, subject_id: int) -> None:
        if self.session.get(GradeGroup, grade_group_id) is None:
            raise BusinessRuleError(f"GradeGroup {grade_group_id} does not exist")
        if self.session.get(Subject, subject_id) is None:
            raise BusinessRuleError(f"Subject {subject_id} does not exist")

    def _validate_hours(self, weekly_hours: int) -> None:
        if weekly_hours <= 0:
            raise BusinessRuleError("weekly_hours must be positive")

    def _ensure_unique(self, grade_group_id: int, subject_id: int) -> None:
        if self.entries.get_by_group_subject(grade_group_id, subject_id) is not None:
            raise ConflictError("That subject is already in this grade group's curriculum")

    def _ensure_within_total(
        self, grade_group_id: int, weekly_hours: int, exclude_id: int | None = None
    ) -> None:
        current = self.entries.total_hours_for_group(grade_group_id, exclude_id=exclude_id)
        if current + weekly_hours > WEEKLY_TOTAL:
            raise BusinessRuleError(
                f"Weekly total for this grade group would be {current + weekly_hours}, "
                f"which exceeds {WEEKLY_TOTAL}"
            )
