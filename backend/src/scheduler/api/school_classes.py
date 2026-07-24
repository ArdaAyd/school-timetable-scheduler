"""HTTP routes for school classes (US-A3). Thin: delegates to SchoolClassService."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.school_class import (
    SchoolClassCreate,
    SchoolClassRead,
    SchoolClassUpdate,
)
from scheduler.services.school_class import SchoolClassService

router = APIRouter(prefix="/school-classes", tags=["school-classes"])


def get_service(db: Session = Depends(get_db)) -> SchoolClassService:
    return SchoolClassService(db)


@router.post("", response_model=SchoolClassRead, status_code=status.HTTP_201_CREATED)
def create_class(data: SchoolClassCreate, service: SchoolClassService = Depends(get_service)):
    return service.create(data)


@router.get("", response_model=list[SchoolClassRead])
def list_classes(service: SchoolClassService = Depends(get_service)):
    return service.list()


@router.get("/{class_id}", response_model=SchoolClassRead)
def get_class(class_id: int, service: SchoolClassService = Depends(get_service)):
    return service.get(class_id)


@router.patch("/{class_id}", response_model=SchoolClassRead)
def update_class(
    class_id: int, data: SchoolClassUpdate, service: SchoolClassService = Depends(get_service)
):
    return service.update(class_id, data)


@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class(class_id: int, service: SchoolClassService = Depends(get_service)):
    service.delete(class_id)
