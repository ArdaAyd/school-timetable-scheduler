"""Tests for the Subject CRUD API (US-A2)."""


def test_create_subject(client, school):
    response = client.post(f"/schools/{school.id}/subjects", json={"name": "Fizik", "kind": "CORE"})

    assert response.status_code == 201
    assert response.json()["kind"] == "CORE"


def test_duplicate_name_conflicts(client, school):
    client.post(f"/schools/{school.id}/subjects", json={"name": "Fizik", "kind": "CORE"})

    response = client.post(f"/schools/{school.id}/subjects", json={"name": "Fizik", "kind": "FREE"})

    assert response.status_code == 409


def test_invalid_kind_rejected(client, school):
    # Schema-level validation (Pydantic) -> 422, not our business 400.
    response = client.post(f"/schools/{school.id}/subjects", json={"name": "X", "kind": "BOGUS"})

    assert response.status_code == 422


def test_get_missing_returns_404(client, school):
    assert client.get(f"/schools/{school.id}/subjects/999999").status_code == 404


def test_update_kind(client, school):
    subject_id = client.post(
        f"/schools/{school.id}/subjects", json={"name": "Fizik", "kind": "CORE"}
    ).json()["id"]

    response = client.patch(f"/schools/{school.id}/subjects/{subject_id}", json={"kind": "FREE"})

    assert response.status_code == 200
    assert response.json()["kind"] == "FREE"


def test_delete_subject(client, school):
    subject_id = client.post(
        f"/schools/{school.id}/subjects", json={"name": "Fizik", "kind": "CORE"}
    ).json()["id"]

    assert client.delete(f"/schools/{school.id}/subjects/{subject_id}").status_code == 204
    assert client.get(f"/schools/{school.id}/subjects/{subject_id}").status_code == 404
