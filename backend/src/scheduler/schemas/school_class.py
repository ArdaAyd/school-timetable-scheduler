"""Pydantic schemas for the SchoolClass API (US-A3)."""

from pydantic import BaseModel, ConfigDict


class SchoolClassBase(BaseModel):
    grade: int
    section: str


class SchoolClassCreate(SchoolClassBase):
    """Body for POST /school-classes."""


class SchoolClassUpdate(BaseModel):
    """Body for PATCH /school-classes/{id}. All fields optional."""

    grade: int | None = None
    section: str | None = None


class SchoolClassRead(SchoolClassBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
