"""Tests for schedule generation (end to end: seed -> solve -> persist -> read)."""

from sqlalchemy import delete, select

from scheduler.models import School, Teacher
from scheduler.seed import seed


def test_generate_full_schedule(client, db_session):
    seed(db_session)
    school = db_session.scalar(select(School))

    response = client.post(f"/schools/{school.id}/schedules")

    assert response.status_code == 201
    assert response.json()["status"] == "OK"


def test_generated_schedule_fills_the_whole_week(client, db_session):
    seed(db_session)
    school = db_session.scalar(select(School))

    schedule_id = client.post(f"/schools/{school.id}/schedules").json()["id"]
    entries = client.get(f"/schools/{school.id}/schedules/{schedule_id}/entries").json()

    assert len(entries) == 36 * 40  # 36 classes x 40 weekly hours


def test_generate_is_infeasible_without_teachers(client, db_session):
    seed(db_session)
    school = db_session.scalar(select(School))
    db_session.execute(delete(Teacher).where(Teacher.school_id == school.id))
    db_session.flush()

    response = client.post(f"/schools/{school.id}/schedules")

    assert response.json()["status"] == "INFEASIBLE"


def test_get_missing_schedule_returns_404(client, school):
    assert client.get(f"/schools/{school.id}/schedules/999999").status_code == 404
