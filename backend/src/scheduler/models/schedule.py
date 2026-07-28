"""Schedule (üretilen program koşusu). ADR-0003."""

import enum
from datetime import datetime

from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from scheduler.core.db import Base


class ScheduleStatus(enum.Enum):
    """Outcome of a generation run."""

    OK = "OK"
    INFEASIBLE = "INFEASIBLE"


class Schedule(Base):
    """One run of the generator; owns up to 1440 ScheduleEntry rows when OK."""

    __tablename__ = "schedules"

    id: Mapped[int] = mapped_column(primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    status: Mapped[ScheduleStatus] = mapped_column(SqlEnum(ScheduleStatus, name="schedule_status"))
