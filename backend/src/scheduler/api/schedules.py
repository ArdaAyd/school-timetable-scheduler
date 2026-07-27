"""HTTP routes for schedule generation and viewing."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.schedule import ScheduleEntryRead, ScheduleRead
from scheduler.services.schedule import ScheduleService

router = APIRouter(prefix="/schedules", tags=["schedules"])


def get_service(db: Session = Depends(get_db)) -> ScheduleService:
    return ScheduleService(db)


@router.post("", response_model=ScheduleRead, status_code=status.HTTP_201_CREATED)
def generate_schedule(service: ScheduleService = Depends(get_service)):
    """Run the solver over the current data and persist the timetable."""
    return service.generate()


@router.get("/{schedule_id}", response_model=ScheduleRead)
def get_schedule(schedule_id: int, service: ScheduleService = Depends(get_service)):
    return service.get(schedule_id)


@router.get("/{schedule_id}/entries", response_model=list[ScheduleEntryRead])
def get_schedule_entries(schedule_id: int, service: ScheduleService = Depends(get_service)):
    return service.entries(schedule_id)
