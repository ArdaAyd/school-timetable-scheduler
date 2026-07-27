"""Tests for schedule generation (end to end: seed -> solve -> persist -> read)."""

from sqlalchemy import delete

from scheduler.models import Teacher
from scheduler.seed import seed


def test_generate_full_schedule(client, db_session):
    seed(db_session)

    response = client.post("/schedules")

    assert response.status_code == 201
    assert response.json()["status"] == "OK"


def test_generated_schedule_fills_the_whole_week(client, db_session):
    seed(db_session)

    schedule_id = client.post("/schedules").json()["id"]
    entries = client.get(f"/schedules/{schedule_id}/entries").json()

    assert len(entries) == 36 * 40  # 36 classes x 40 weekly hours


def test_generate_is_infeasible_without_teachers(client, db_session):
    seed(db_session)
    db_session.execute(delete(Teacher))  # remove the whole teacher pool
    db_session.flush()

    response = client.post("/schedules")

    assert response.json()["status"] == "INFEASIBLE"


def test_get_missing_schedule_returns_404(client):
    assert client.get("/schedules/999999").status_code == 404
