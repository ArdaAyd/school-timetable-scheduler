"""Pydantic schemas for the Teacher API (US-A1)."""

from pydantic import BaseModel, ConfigDict


class TeacherBase(BaseModel):
    name: str
    subject_id: int
    grade_group_id: int | None = None
    max_hours: int = 24


class TeacherCreate(TeacherBase):
    """Body for POST /teachers."""


class TeacherUpdate(BaseModel):
    """Body for PATCH /teachers/{id}. All fields optional (partial update)."""

    name: str | None = None
    subject_id: int | None = None
    grade_group_id: int | None = None
    max_hours: int | None = None


class TeacherRead(TeacherBase):
    """Response shape. `from_attributes` lets FastAPI read straight off the ORM object."""

    model_config = ConfigDict(from_attributes=True)

    id: int
