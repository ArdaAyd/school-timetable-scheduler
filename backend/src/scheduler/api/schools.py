"""HTTP routes for schools (the tenant)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.school import SchoolCreate, SchoolRead
from scheduler.services.school import SchoolService

router = APIRouter(prefix="/schools", tags=["schools"])


def get_service(db: Session = Depends(get_db)) -> SchoolService:
    return SchoolService(db)


@router.post("", response_model=SchoolRead, status_code=status.HTTP_201_CREATED)
def create_school(data: SchoolCreate, service: SchoolService = Depends(get_service)):
    return service.create(data)


@router.get("", response_model=list[SchoolRead])
def list_schools(service: SchoolService = Depends(get_service)):
    return service.list()


@router.get("/{school_id}", response_model=SchoolRead)
def get_school(school_id: int, service: SchoolService = Depends(get_service)):
    return service.get(school_id)


@router.delete("/{school_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_school(school_id: int, service: SchoolService = Depends(get_service)):
    service.delete(school_id)
