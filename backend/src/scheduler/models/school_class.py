"""SchoolClass (sınıf/şube) — e.g. 5-A. ADR-0003."""

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from scheduler.core.db import Base


class SchoolClass(Base):
    """A single class such as grade 5, section A. Kademe is derived from `grade`."""

    __tablename__ = "school_classes"

    id: Mapped[int] = mapped_column(primary_key=True)
    grade: Mapped[int] = mapped_column()
    section: Mapped[str] = mapped_column()

    __table_args__ = (
        UniqueConstraint("grade", "section", name="grade_section"),
        CheckConstraint("grade >= 1 AND grade <= 12", name="grade_range"),
    )
