"""Business logic for teachers, scoped to a school. Validation (K3) + orchestration."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from scheduler.models import GradeGroup, School, Subject, SubjectKind, Teacher
from scheduler.repositories.teacher import TeacherRepository
from scheduler.schemas.teacher import TeacherCreate, TeacherUpdate
from scheduler.services.errors import BusinessRuleError, NotFoundError


class TeacherService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.teachers = TeacherRepository(session)

    def create(self, school_id: int, data: TeacherCreate) -> Teacher:
        self._ensure_school(school_id)
        self._validate(school_id, data.subject_id, data.grade_group_id)
        teacher = self.teachers.add(Teacher(school_id=school_id, **data.model_dump()))
        self.session.commit()
        self.session.refresh(teacher)
        return teacher

    def list(self, school_id: int) -> list[Teacher]:
        self._ensure_school(school_id)
        return self.teachers.list(school_id)

    def get(self, school_id: int, teacher_id: int) -> Teacher:
        teacher = self.teachers.get(school_id, teacher_id)
        if teacher is None:
            raise NotFoundError(f"Teacher {teacher_id} not found")
        return teacher

    def update(self, school_id: int, teacher_id: int, data: TeacherUpdate) -> Teacher:
        teacher = self.get(school_id, teacher_id)
        changes = data.model_dump(exclude_unset=True)
        self._validate(
            school_id,
            changes.get("subject_id", teacher.subject_id),
            changes.get("grade_group_id", teacher.grade_group_id),
        )
        for field, value in changes.items():
            setattr(teacher, field, value)
        self.session.commit()
        self.session.refresh(teacher)
        return teacher

    def delete(self, school_id: int, teacher_id: int) -> None:
        self.teachers.delete(self.get(school_id, teacher_id))
        self.session.commit()

    def _ensure_school(self, school_id: int) -> None:
        if self.session.get(School, school_id) is None:
            raise NotFoundError(f"School {school_id} not found")

    def _validate(self, school_id: int, subject_id: int, grade_group_id: int | None) -> None:
        subject = self.session.scalar(
            select(Subject).where(Subject.id == subject_id, Subject.school_id == school_id)
        )
        if subject is None:
            raise BusinessRuleError(f"Subject {subject_id} does not exist in this school")
        if subject.kind is SubjectKind.CORE and grade_group_id is None:
            raise BusinessRuleError("A CORE-subject teacher must have a grade group")
        if subject.kind is SubjectKind.FREE and grade_group_id is not None:
            raise BusinessRuleError("A FREE-subject teacher must not have a grade group")
        if grade_group_id is not None and self.session.get(GradeGroup, grade_group_id) is None:
            raise BusinessRuleError(f"GradeGroup {grade_group_id} does not exist")
