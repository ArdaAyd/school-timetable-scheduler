"""HTTP routes for a school's curriculum entries (US-A2)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.curriculum import (
    CurriculumEntryCreate,
    CurriculumEntryRead,
    CurriculumEntryUpdate,
)
from scheduler.services.curriculum import CurriculumService

router = APIRouter(prefix="/schools/{school_id}/curriculum-entries", tags=["curriculum"])


def get_service(db: Session = Depends(get_db)) -> CurriculumService:
    return CurriculumService(db)


@router.post("", response_model=CurriculumEntryRead, status_code=status.HTTP_201_CREATED)
def create_entry(
    school_id: int,
    data: CurriculumEntryCreate,
    service: CurriculumService = Depends(get_service),
):
    return service.create(school_id, data)


@router.get("", response_model=list[CurriculumEntryRead])
def list_entries(school_id: int, service: CurriculumService = Depends(get_service)):
    return service.list(school_id)


@router.get("/{entry_id}", response_model=CurriculumEntryRead)
def get_entry(school_id: int, entry_id: int, service: CurriculumService = Depends(get_service)):
    return service.get(school_id, entry_id)


@router.patch("/{entry_id}", response_model=CurriculumEntryRead)
def update_entry(
    school_id: int,
    entry_id: int,
    data: CurriculumEntryUpdate,
    service: CurriculumService = Depends(get_service),
):
    return service.update(school_id, entry_id, data)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(school_id: int, entry_id: int, service: CurriculumService = Depends(get_service)):
    service.delete(school_id, entry_id)
