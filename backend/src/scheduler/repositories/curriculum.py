"""Data access for CurriculumEntry, scoped to a school."""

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

    def get(self, school_id: int, entry_id: int) -> CurriculumEntry | None:
        return self.session.scalar(
            select(CurriculumEntry).where(
                CurriculumEntry.id == entry_id, CurriculumEntry.school_id == school_id
            )
        )

    def get_by_group_subject(
        self, school_id: int, grade_group_id: int, subject_id: int
    ) -> CurriculumEntry | None:
        return self.session.scalar(
            select(CurriculumEntry).where(
                CurriculumEntry.school_id == school_id,
                CurriculumEntry.grade_group_id == grade_group_id,
                CurriculumEntry.subject_id == subject_id,
            )
        )

    def total_hours_for_group(
        self, school_id: int, grade_group_id: int, exclude_id: int | None = None
    ) -> int:
        stmt = select(func.coalesce(func.sum(CurriculumEntry.weekly_hours), 0)).where(
            CurriculumEntry.school_id == school_id,
            CurriculumEntry.grade_group_id == grade_group_id,
        )
        if exclude_id is not None:
            stmt = stmt.where(CurriculumEntry.id != exclude_id)
        return self.session.scalar(stmt) or 0

    def list(self, school_id: int) -> list[CurriculumEntry]:
        return list(
            self.session.scalars(
                select(CurriculumEntry).where(CurriculumEntry.school_id == school_id)
            )
        )

    def delete(self, entry: CurriculumEntry) -> None:
        self.session.delete(entry)
