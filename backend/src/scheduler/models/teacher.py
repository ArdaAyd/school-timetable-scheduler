"""Teacher (öğretmen) — a single-branch teacher in the pool. ADR-0003."""

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from scheduler.core.db import Base


class Teacher(Base):
    """A teacher of exactly one subject.

    `grade_group_id` is set for CORE-subject teachers (kademe-locked) and NULL for
    FREE-subject teachers (any kademe) — see K3.
    """

    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"))
    name: Mapped[str] = mapped_column()
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    grade_group_id: Mapped[int | None] = mapped_column(ForeignKey("grade_groups.id"))
    max_hours: Mapped[int] = mapped_column(default=24)
