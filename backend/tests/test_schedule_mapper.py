"""Tests for the DB -> Problem mapper (uses the seeded example school)."""

from sqlalchemy import select

from scheduler.engine.types import TOTAL_BLOCKS
from scheduler.models import School
from scheduler.seed import seed
from scheduler.services.schedule_mapper import build_problem


def test_build_problem_from_seed(db_session):
    seed(db_session)
    school = db_session.scalar(select(School))

    problem = build_problem(db_session, school.id)

    assert len(problem.classes) == 36
    assert len(problem.teachers) == 66
    for school_class in problem.classes:
        assert len(school_class.courses) == 8
        assert sum(course.blocks for course in school_class.courses) == TOTAL_BLOCKS


def test_hours_convert_to_blocks(db_session):
    seed(db_session)
    school = db_session.scalar(select(School))

    problem = build_problem(db_session, school.id)

    assert all(t.max_blocks == 12 for t in problem.teachers)
