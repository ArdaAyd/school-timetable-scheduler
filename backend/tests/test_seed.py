"""Tests for the seed script (US-A4) and its feasibility math."""

from sqlalchemy import func, select

from scheduler.models import CurriculumEntry, GradeGroup, SchoolClass, Subject, Teacher
from scheduler.seed import seed, teachers_needed


def test_teachers_needed_math():
    # 24h cap / 10h per class -> 2 whole classes per teacher
    assert teachers_needed(24, 10) == 12
    # 24h cap / 4h per class -> 6 classes per teacher
    assert teachers_needed(24, 4) == 4
    # 24h cap / 2h per class -> 12 classes per teacher
    assert teachers_needed(36, 2) == 3


def test_seed_populates_feasible_dataset(db_session):
    seed(db_session)

    expected = {GradeGroup: 2, Subject: 9, CurriculumEntry: 16, SchoolClass: 36, Teacher: 66}
    for model, count in expected.items():
        assert db_session.scalar(select(func.count()).select_from(model)) == count


def test_seed_curriculum_sums_to_40_per_grade_group(db_session):
    seed(db_session)

    for group in db_session.scalars(select(GradeGroup)):
        total = db_session.scalar(
            select(func.sum(CurriculumEntry.weekly_hours)).where(
                CurriculumEntry.grade_group_id == group.id
            )
        )
        assert total == 40


def test_seed_is_idempotent(db_session):
    seed(db_session)
    seed(db_session)  # second run must not duplicate anything

    assert db_session.scalar(select(func.count()).select_from(Teacher)) == 66
