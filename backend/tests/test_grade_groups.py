"""Tests for the read-only grade-groups endpoint."""

from scheduler.seed import seed


def test_list_grade_groups(client, db_session):
    seed(db_session)

    response = client.get("/grade-groups")

    assert response.status_code == 200
    names = [g["name"] for g in response.json()]
    assert names == ["İlkokul", "Orta+Lise"]
