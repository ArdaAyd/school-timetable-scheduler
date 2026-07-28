"""HTTP routes for generating and reading a school's schedules."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.schedule import ScheduleEntryRead, ScheduleRead
from scheduler.services.schedule import ScheduleService

router = APIRouter(prefix="/schools/{school_id}/schedules", tags=["schedules"])


def get_service(db: Session = Depends(get_db)) -> ScheduleService:
    return ScheduleService(db)


@router.post("", response_model=ScheduleRead, status_code=status.HTTP_201_CREATED)
def generate_schedule(school_id: int, service: ScheduleService = Depends(get_service)):
    """Run the solver over this school's data and persist the timetable."""
    return service.generate(school_id)


@router.get("/{schedule_id}", response_model=ScheduleRead)
def get_schedule(school_id: int, schedule_id: int, service: ScheduleService = Depends(get_service)):
    return service.get(school_id, schedule_id)


@router.get("/{schedule_id}/entries", response_model=list[ScheduleEntryRead])
def get_schedule_entries(
    school_id: int, schedule_id: int, service: ScheduleService = Depends(get_service)
):
    return service.entries(school_id, schedule_id)
