"""Pydantic schemas for the CurriculumEntry API (US-A2)."""

from pydantic import BaseModel, ConfigDict


class CurriculumEntryBase(BaseModel):
    grade_group_id: int
    subject_id: int
    weekly_hours: int


class CurriculumEntryCreate(CurriculumEntryBase):
    """Body for POST /curriculum-entries."""


class CurriculumEntryUpdate(BaseModel):
    """Body for PATCH. Only the hours are editable — changing the
    (grade group, subject) pair means deleting and creating another entry."""

    weekly_hours: int | None = None


class CurriculumEntryRead(CurriculumEntryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
