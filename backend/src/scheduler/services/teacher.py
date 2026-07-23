"""Business logic for teachers: validation (K3) + orchestration."""

from sqlalchemy.orm import Session

from scheduler.models import GradeGroup, Subject, SubjectKind, Teacher
from scheduler.repositories.teacher import TeacherRepository
from scheduler.schemas.teacher import TeacherCreate, TeacherUpdate
from scheduler.services.errors import BusinessRuleError, NotFoundError


class TeacherService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.teachers = TeacherRepository(session)

    def create(self, data: TeacherCreate) -> Teacher:
        self._validate(data.subject_id, data.grade_group_id)
        teacher = self.teachers.add(Teacher(**data.model_dump()))
        self.session.commit()
        self.session.refresh(teacher)
        return teacher

    def list(self) -> list[Teacher]:
        return self.teachers.list()

    def get(self, teacher_id: int) -> Teacher:
        teacher = self.teachers.get(teacher_id)
        if teacher is None:
            raise NotFoundError(f"Teacher {teacher_id} not found")
        return teacher

    def update(self, teacher_id: int, data: TeacherUpdate) -> Teacher:
        teacher = self.get(teacher_id)
        changes = data.model_dump(exclude_unset=True)  # only fields the client sent
        self._validate(
            changes.get("subject_id", teacher.subject_id),
            changes.get("grade_group_id", teacher.grade_group_id),
        )
        for field, value in changes.items():
            setattr(teacher, field, value)
        self.session.commit()
        self.session.refresh(teacher)
        return teacher

    def delete(self, teacher_id: int) -> None:
        self.teachers.delete(self.get(teacher_id))
        self.session.commit()

    def _validate(self, subject_id: int, grade_group_id: int | None) -> None:
        """Enforce K3: CORE teacher needs a kademe; FREE teacher must not have one."""
        subject = self.session.get(Subject, subject_id)
        if subject is None:
            raise BusinessRuleError(f"Subject {subject_id} does not exist")
        if subject.kind is SubjectKind.CORE and grade_group_id is None:
            raise BusinessRuleError("A CORE-subject teacher must have a grade group")
        if subject.kind is SubjectKind.FREE and grade_group_id is not None:
            raise BusinessRuleError("A FREE-subject teacher must not have a grade group")
        if grade_group_id is not None and self.session.get(GradeGroup, grade_group_id) is None:
            raise BusinessRuleError(f"GradeGroup {grade_group_id} does not exist")
