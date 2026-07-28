"""Pydantic schema for grade groups (global reference data)."""

from pydantic import BaseModel, ConfigDict


class GradeGroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    min_grade: int
    max_grade: int
