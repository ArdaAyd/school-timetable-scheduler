"""HTTP routes for a school's subjects (US-A2)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.subject import SubjectCreate, SubjectRead, SubjectUpdate
from scheduler.services.subject import SubjectService

router = APIRouter(prefix="/schools/{school_id}/subjects", tags=["subjects"])


def get_service(db: Session = Depends(get_db)) -> SubjectService:
    return SubjectService(db)


@router.post("", response_model=SubjectRead, status_code=status.HTTP_201_CREATED)
def create_subject(
    school_id: int, data: SubjectCreate, service: SubjectService = Depends(get_service)
):
    return service.create(school_id, data)


@router.get("", response_model=list[SubjectRead])
def list_subjects(school_id: int, service: SubjectService = Depends(get_service)):
    return service.list(school_id)


@router.get("/{subject_id}", response_model=SubjectRead)
def get_subject(school_id: int, subject_id: int, service: SubjectService = Depends(get_service)):
    return service.get(school_id, subject_id)


@router.patch("/{subject_id}", response_model=SubjectRead)
def update_subject(
    school_id: int,
    subject_id: int,
    data: SubjectUpdate,
    service: SubjectService = Depends(get_service),
):
    return service.update(school_id, subject_id, data)


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(school_id: int, subject_id: int, service: SubjectService = Depends(get_service)):
    service.delete(school_id, subject_id)
