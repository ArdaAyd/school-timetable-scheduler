"""Data access for CurriculumEntry."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from scheduler.models import CurriculumEntry


class CurriculumRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, entry: CurriculumEntry) -> CurriculumEntry:
        self.session.add(entry)
        self.session.flush()
        return entry

    def get(self, entry_id: int) -> CurriculumEntry | None:
        return self.session.get(CurriculumEntry, entry_id)

    def get_by_group_subject(self, grade_group_id: int, subject_id: int) -> CurriculumEntry | None:
        return self.session.scalar(
            select(CurriculumEntry).where(
                CurriculumEntry.grade_group_id == grade_group_id,
                CurriculumEntry.subject_id == subject_id,
            )
        )

    def total_hours_for_group(self, grade_group_id: int, exclude_id: int | None = None) -> int:
        """SUM(weekly_hours) for a grade group — the cross-row rule needs this."""
        stmt = select(func.coalesce(func.sum(CurriculumEntry.weekly_hours), 0)).where(
            CurriculumEntry.grade_group_id == grade_group_id
        )
        if exclude_id is not None:
            stmt = stmt.where(CurriculumEntry.id != exclude_id)
        return self.session.scalar(stmt) or 0

    def list(self) -> list[CurriculumEntry]:
        return list(self.session.scalars(select(CurriculumEntry)))

    def delete(self, entry: CurriculumEntry) -> None:
        self.session.delete(entry)
