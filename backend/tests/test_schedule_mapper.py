"""Tests for the DB -> Problem mapper (uses the seeded dataset)."""

from scheduler.engine.types import TOTAL_BLOCKS
from scheduler.seed import seed
from scheduler.services.schedule_mapper import build_problem


def test_build_problem_from_seed(db_session):
    seed(db_session)

    problem = build_problem(db_session)

    assert len(problem.classes) == 36
    assert len(problem.teachers) == 66
    # every class carries a full curriculum of 8 courses totalling 20 blocks (40 hours)
    for school_class in problem.classes:
        assert len(school_class.courses) == 8
        assert sum(course.blocks for course in school_class.courses) == TOTAL_BLOCKS


def test_hours_convert_to_blocks(db_session):
    seed(db_session)

    problem = build_problem(db_session)

    # a teacher's 24h cap becomes 12 blocks
    assert all(t.max_blocks == 12 for t in problem.teachers)
