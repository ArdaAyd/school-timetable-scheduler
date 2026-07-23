"""GradeGroup (kademe) — a configurable band of grades. See ADR-0003 (K3)."""

from sqlalchemy import CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from scheduler.core.db import Base


class GradeGroup(Base):
    """A band of grades, e.g. İlkokul (1-4) or Orta+Lise (5-12).

    Config-driven: changing the bands is a data change, not a code change.
    """

    __tablename__ = "grade_groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    min_grade: Mapped[int] = mapped_column()
    max_grade: Mapped[int] = mapped_column()

    __table_args__ = (
        CheckConstraint("min_grade >= 1 AND max_grade <= 12", name="grade_bounds"),
        CheckConstraint("min_grade <= max_grade", name="grade_order"),
    )
