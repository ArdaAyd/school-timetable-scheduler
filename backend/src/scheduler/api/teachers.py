"""HTTP routes for a school's teachers (US-A1)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.schemas.teacher import TeacherCreate, TeacherRead, TeacherUpdate
from scheduler.services.teacher import TeacherService

router = APIRouter(prefix="/schools/{school_id}/teachers", tags=["teachers"])


def get_service(db: Session = Depends(get_db)) -> TeacherService:
    return TeacherService(db)


@router.post("", response_model=TeacherRead, status_code=status.HTTP_201_CREATED)
def create_teacher(
    school_id: int, data: TeacherCreate, service: TeacherService = Depends(get_service)
):
    return service.create(school_id, data)


@router.get("", response_model=list[TeacherRead])
def list_teachers(school_id: int, service: TeacherService = Depends(get_service)):
    return service.list(school_id)


@router.get("/{teacher_id}", response_model=TeacherRead)
def get_teacher(school_id: int, teacher_id: int, service: TeacherService = Depends(get_service)):
    return service.get(school_id, teacher_id)


@router.patch("/{teacher_id}", response_model=TeacherRead)
def update_teacher(
    school_id: int,
    teacher_id: int,
    data: TeacherUpdate,
    service: TeacherService = Depends(get_service),
):
    return service.update(school_id, teacher_id, data)


@router.delete("/{teacher_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_teacher(school_id: int, teacher_id: int, service: TeacherService = Depends(get_service)):
    service.delete(school_id, teacher_id)
