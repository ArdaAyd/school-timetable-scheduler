"""Tests for the School CRUD API."""

from sqlalchemy import select

from scheduler.models import School
from scheduler.seed import seed


def test_create_school(client):
    response = client.post("/schools", json={"name": "Okul A"})

    assert response.status_code == 201
    assert response.json()["name"] == "Okul A"


def test_duplicate_name_conflicts(client):
    client.post("/schools", json={"name": "Okul A"})

    assert client.post("/schools", json={"name": "Okul A"}).status_code == 409


def test_get_missing_returns_404(client):
    assert client.get("/schools/999999").status_code == 404


def test_delete_empty_school(client):
    school_id = client.post("/schools", json={"name": "Okul A"}).json()["id"]

    assert client.delete(f"/schools/{school_id}").status_code == 204
    assert client.get(f"/schools/{school_id}").status_code == 404


def test_list_includes_created(client):
    before = len(client.get("/schools").json())

    client.post("/schools", json={"name": "Okul B"})

    assert len(client.get("/schools").json()) == before + 1


def test_delete_school_with_data_cascades(client):
    school_id = client.post("/schools", json={"name": "Okul A"}).json()["id"]
    client.post(f"/schools/{school_id}/subjects", json={"name": "Matematik", "kind": "CORE"})

    assert client.delete(f"/schools/{school_id}").status_code == 204
    assert client.get(f"/schools/{school_id}").status_code == 404


def test_cannot_delete_example_school(client, db_session):
    seed(db_session)
    school = db_session.scalar(select(School))  # "Örnek Okul"

    assert client.delete(f"/schools/{school.id}").status_code == 400
    assert client.get(f"/schools/{school.id}").status_code == 200  # still there
