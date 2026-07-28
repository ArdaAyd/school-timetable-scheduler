"""Subject (ders) — a teachable branch. See ADR-0003."""

import enum

from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from scheduler.core.db import Base


class SubjectKind(enum.Enum):
    """Whether a subject's teacher is locked to one kademe (K3)."""

    CORE = "CORE"  # Türkçe, Matematik, İngilizce, Fen, Hayat Bilgisi — kademe-locked
    FREE = "FREE"  # Resim, Müzik, Beden, Satranç — teach any kademe


class Subject(Base):
    """A branch such as Matematik or Müzik, owned by a school."""

    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"))
    name: Mapped[str] = mapped_column()
    kind: Mapped[SubjectKind] = mapped_column(SqlEnum(SubjectKind, name="subject_kind"))

    __table_args__ = (UniqueConstraint("school_id", "name", name="school_subject_name"),)
