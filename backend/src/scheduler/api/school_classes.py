"""HTTP routes for a school's classes (US-A3)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.school_class import (
    SchoolClassCreate,
    SchoolClassRead,
    SchoolClassUpdate,
)
from scheduler.services.school_class import SchoolClassService

router = APIRouter(prefix="/schools/{school_id}/school-classes", tags=["school-classes"])


def get_service(db: Session = Depends(get_db)) -> SchoolClassService:
    return SchoolClassService(db)


@router.post("", response_model=SchoolClassRead, status_code=status.HTTP_201_CREATED)
def create_class(
    school_id: int, data: SchoolClassCreate, service: SchoolClassService = Depends(get_service)
):
    return service.create(school_id, data)


@router.get("", response_model=list[SchoolClassRead])
def list_classes(school_id: int, service: SchoolClassService = Depends(get_service)):
    return service.list(school_id)


@router.get("/{class_id}", response_model=SchoolClassRead)
def get_class(school_id: int, class_id: int, service: SchoolClassService = Depends(get_service)):
    return service.get(school_id, class_id)


@router.patch("/{class_id}", response_model=SchoolClassRead)
def update_class(
    school_id: int,
    class_id: int,
    data: SchoolClassUpdate,
    service: SchoolClassService = Depends(get_service),
):
    return service.update(school_id, class_id, data)


@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class(school_id: int, class_id: int, service: SchoolClassService = Depends(get_service)):
    service.delete(school_id, class_id)
