"""CurriculumEntry (müfredat) — weekly hours of a subject in a grade band. ADR-0003."""

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from scheduler.core.db import Base


class CurriculumEntry(Base):
    """How many weekly hours of `subject` a class in `grade_group` receives.

    Kept per grade band (not per class) so the 12/24 classes that share a band
    share one row (DRY).
    """

    __tablename__ = "curriculum_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"))
    grade_group_id: Mapped[int] = mapped_column(ForeignKey("grade_groups.id"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    weekly_hours: Mapped[int] = mapped_column()

    __table_args__ = (
        UniqueConstraint(
            "school_id", "grade_group_id", "subject_id", name="school_grade_group_subject"
        ),
        CheckConstraint("weekly_hours > 0", name="weekly_hours_positive"),
    )
