"""Pydantic schemas for the Schedule API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from scheduler.models import ScheduleStatus


class ScheduleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: ScheduleStatus
    created_at: datetime


class ScheduleEntryRead(BaseModel):
    """One filled cell of the timetable (one lesson hour)."""

    model_config = ConfigDict(from_attributes=True)

    school_class_id: int
    day: int  # 1-5
    period: int  # 1-8
    subject_id: int
    teacher_id: int
