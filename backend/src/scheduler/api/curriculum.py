"""HTTP routes for curriculum entries (US-A2)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.curriculum import (
    CurriculumEntryCreate,
    CurriculumEntryRead,
    CurriculumEntryUpdate,
)
from scheduler.services.curriculum import CurriculumService

router = APIRouter(prefix="/curriculum-entries", tags=["curriculum"])


def get_service(db: Session = Depends(get_db)) -> CurriculumService:
    return CurriculumService(db)


@router.post("", response_model=CurriculumEntryRead, status_code=status.HTTP_201_CREATED)
def create_entry(data: CurriculumEntryCreate, service: CurriculumService = Depends(get_service)):
    return service.create(data)


@router.get("", response_model=list[CurriculumEntryRead])
def list_entries(service: CurriculumService = Depends(get_service)):
    return service.list()


@router.get("/{entry_id}", response_model=CurriculumEntryRead)
def get_entry(entry_id: int, service: CurriculumService = Depends(get_service)):
    return service.get(entry_id)


@router.patch("/{entry_id}", response_model=CurriculumEntryRead)
def update_entry(
    entry_id: int,
    data: CurriculumEntryUpdate,
    service: CurriculumService = Depends(get_service),
):
    return service.update(entry_id, data)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(entry_id: int, service: CurriculumService = Depends(get_service)):
    service.delete(entry_id)
