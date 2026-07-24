"""Pydantic schemas for the Subject API (US-A2)."""

from pydantic import BaseModel, ConfigDict

from scheduler.models import SubjectKind


class SubjectBase(BaseModel):
    name: str
    kind: SubjectKind  # Pydantic rejects anything but CORE/FREE (auto 422)


class SubjectCreate(SubjectBase):
    """Body for POST /subjects."""


class SubjectUpdate(BaseModel):
    """Body for PATCH /subjects/{id}. All fields optional."""

    name: str | None = None
    kind: SubjectKind | None = None


class SubjectRead(SubjectBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
