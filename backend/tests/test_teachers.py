"""Tests for the Teacher CRUD API (US-A1) and its K3 validation."""


def test_create_core_teacher(client, school, core_subject, grade_group):
    response = client.post(
        f"/schools/{school.id}/teachers",
        json={"name": "Ahmet", "subject_id": core_subject.id, "grade_group_id": grade_group.id},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Ahmet"
    assert body["max_hours"] == 24  # schema default


def test_create_free_teacher_without_group(client, school, free_subject):
    response = client.post(
        f"/schools/{school.id}/teachers", json={"name": "Elif", "subject_id": free_subject.id}
    )

    assert response.status_code == 201
    assert response.json()["grade_group_id"] is None


def test_core_teacher_requires_group(client, school, core_subject):
    response = client.post(
        f"/schools/{school.id}/teachers", json={"name": "X", "subject_id": core_subject.id}
    )

    assert response.status_code == 400


def test_free_teacher_rejects_group(client, school, free_subject, grade_group):
    response = client.post(
        f"/schools/{school.id}/teachers",
        json={"name": "X", "subject_id": free_subject.id, "grade_group_id": grade_group.id},
    )

    assert response.status_code == 400


def test_unknown_subject_rejected(client, school):
    response = client.post(
        f"/schools/{school.id}/teachers", json={"name": "X", "subject_id": 999999}
    )

    assert response.status_code == 400


def test_get_missing_returns_404(client, school):
    assert client.get(f"/schools/{school.id}/teachers/999999").status_code == 404


def test_update_teacher_max_hours(client, school, core_subject, grade_group):
    teacher_id = client.post(
        f"/schools/{school.id}/teachers",
        json={"name": "A", "subject_id": core_subject.id, "grade_group_id": grade_group.id},
    ).json()["id"]

    response = client.patch(f"/schools/{school.id}/teachers/{teacher_id}", json={"max_hours": 20})

    assert response.status_code == 200
    assert response.json()["max_hours"] == 20


def test_delete_teacher(client, school, core_subject, grade_group):
    teacher_id = client.post(
        f"/schools/{school.id}/teachers",
        json={"name": "A", "subject_id": core_subject.id, "grade_group_id": grade_group.id},
    ).json()["id"]

    assert client.delete(f"/schools/{school.id}/teachers/{teacher_id}").status_code == 204
    assert client.get(f"/schools/{school.id}/teachers/{teacher_id}").status_code == 404


def test_list_includes_created(client, school, core_subject, grade_group):
    before = len(client.get(f"/schools/{school.id}/teachers").json())

    client.post(
        f"/schools/{school.id}/teachers",
        json={"name": "A", "subject_id": core_subject.id, "grade_group_id": grade_group.id},
    )

    assert len(client.get(f"/schools/{school.id}/teachers").json()) == before + 1
