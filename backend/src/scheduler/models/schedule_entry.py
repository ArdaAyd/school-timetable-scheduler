"""ScheduleEntry (program hücresi) — one class, one slot, one subject+teacher. ADR-0003."""

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from scheduler.core.db import Base


class ScheduleEntry(Base):
    """A single filled cell of a generated timetable.

    The two UNIQUE constraints are what make clashes impossible at the DB level:
    a class can't be in two places at once, and neither can a teacher.
    """

    __tablename__ = "schedule_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id"))
    school_class_id: Mapped[int] = mapped_column(ForeignKey("school_classes.id"))
    day: Mapped[int] = mapped_column()
    period: Mapped[int] = mapped_column()
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"))

    __table_args__ = (
        UniqueConstraint("schedule_id", "school_class_id", "day", "period", name="class_slot"),
        UniqueConstraint("schedule_id", "teacher_id", "day", "period", name="teacher_slot"),
        CheckConstraint("day >= 1 AND day <= 5", name="day_range"),
        CheckConstraint("period >= 1 AND period <= 8", name="period_range"),
    )
