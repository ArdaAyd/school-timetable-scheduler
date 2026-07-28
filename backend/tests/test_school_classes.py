"""Tests for the SchoolClass CRUD API (US-A3)."""


def test_create_class(client, school):
    response = client.post(
        f"/schools/{school.id}/school-classes", json={"grade": 5, "section": "A"}
    )

    assert response.status_code == 201
    body = response.json()
    assert body["grade"] == 5
    assert body["section"] == "A"


def test_duplicate_class_conflicts(client, school):
    client.post(f"/schools/{school.id}/school-classes", json={"grade": 5, "section": "A"})

    response = client.post(
        f"/schools/{school.id}/school-classes", json={"grade": 5, "section": "A"}
    )

    assert response.status_code == 409


def test_invalid_grade_rejected(client, school):
    response = client.post(
        f"/schools/{school.id}/school-classes", json={"grade": 13, "section": "A"}
    )

    assert response.status_code == 400


def test_invalid_section_rejected(client, school):
    response = client.post(
        f"/schools/{school.id}/school-classes", json={"grade": 5, "section": "D"}
    )

    assert response.status_code == 400


def test_get_missing_returns_404(client, school):
    assert client.get(f"/schools/{school.id}/school-classes/999999").status_code == 404


def test_update_section(client, school):
    class_id = client.post(
        f"/schools/{school.id}/school-classes", json={"grade": 5, "section": "A"}
    ).json()["id"]

    response = client.patch(
        f"/schools/{school.id}/school-classes/{class_id}", json={"section": "B"}
    )

    assert response.status_code == 200
    assert response.json()["section"] == "B"


def test_update_into_existing_conflicts(client, school):
    client.post(f"/schools/{school.id}/school-classes", json={"grade": 5, "section": "A"})
    class_id = client.post(
        f"/schools/{school.id}/school-classes", json={"grade": 5, "section": "B"}
    ).json()["id"]

    response = client.patch(
        f"/schools/{school.id}/school-classes/{class_id}", json={"section": "A"}
    )

    assert response.status_code == 409


def test_delete_class(client, school):
    class_id = client.post(
        f"/schools/{school.id}/school-classes", json={"grade": 5, "section": "A"}
    ).json()["id"]

    assert client.delete(f"/schools/{school.id}/school-classes/{class_id}").status_code == 204
    assert client.get(f"/schools/{school.id}/school-classes/{class_id}").status_code == 404
