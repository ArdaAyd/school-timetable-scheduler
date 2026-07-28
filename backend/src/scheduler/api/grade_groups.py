"""Read-only routes for the global grade groups (İlkokul, Orta+Lise)."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.core.db import get_db
from scheduler.models import GradeGroup
from scheduler.schemas.grade_group import GradeGroupRead

router = APIRouter(prefix="/grade-groups", tags=["grade-groups"])


@router.get("", response_model=list[GradeGroupRead])
def list_grade_groups(db: Session = Depends(get_db)):
    return list(db.scalars(select(GradeGroup).order_by(GradeGroup.min_grade)))
