"""HTTP routes for subjects (US-A2). Thin: delegates to SubjectService."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.subject import SubjectCreate, SubjectRead, SubjectUpdate
from scheduler.services.subject import SubjectService

router = APIRouter(prefix="/subjects", tags=["subjects"])


def get_service(db: Session = Depends(get_db)) -> SubjectService:
    return SubjectService(db)


@router.post("", response_model=SubjectRead, status_code=status.HTTP_201_CREATED)
def create_subject(data: SubjectCreate, service: SubjectService = Depends(get_service)):
    return service.create(data)


@router.get("", response_model=list[SubjectRead])
def list_subjects(service: SubjectService = Depends(get_service)):
    return service.list()


@router.get("/{subject_id}", response_model=SubjectRead)
def get_subject(subject_id: int, service: SubjectService = Depends(get_service)):
    return service.get(subject_id)


@router.patch("/{subject_id}", response_model=SubjectRead)
def update_subject(
    subject_id: int, data: SubjectUpdate, service: SubjectService = Depends(get_service)
):
    return service.update(subject_id, data)


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(subject_id: int, service: SubjectService = Depends(get_service)):
    service.delete(subject_id)
