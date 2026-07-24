"""Tests for the CurriculumEntry CRUD API (US-A2), incl. the 40-hour cross-row rule."""


def test_create_entry(client, grade_group, core_subject):
    response = client.post(
        "/curriculum-entries",
        json={
            "grade_group_id": grade_group.id,
            "subject_id": core_subject.id,
            "weekly_hours": 10,
        },
    )

    assert response.status_code == 201
    assert response.json()["weekly_hours"] == 10


def test_duplicate_group_subject_conflicts(client, grade_group, core_subject):
    payload = {
        "grade_group_id": grade_group.id,
        "subject_id": core_subject.id,
        "weekly_hours": 10,
    }
    client.post("/curriculum-entries", json=payload)

    assert client.post("/curriculum-entries", json=payload).status_code == 409


def test_exceeding_weekly_total_rejected(client, grade_group, core_subject, free_subject):
    client.post(
        "/curriculum-entries",
        json={
            "grade_group_id": grade_group.id,
            "subject_id": core_subject.id,
            "weekly_hours": 40,
        },
    )

    response = client.post(
        "/curriculum-entries",
        json={
            "grade_group_id": grade_group.id,
            "subject_id": free_subject.id,
            "weekly_hours": 1,
        },
    )

    assert response.status_code == 400


def test_unknown_subject_rejected(client, grade_group):
    response = client.post(
        "/curriculum-entries",
        json={"grade_group_id": grade_group.id, "subject_id": 999999, "weekly_hours": 10},
    )

    assert response.status_code == 400


def test_non_positive_hours_rejected(client, grade_group, core_subject):
    response = client.post(
        "/curriculum-entries",
        json={
            "grade_group_id": grade_group.id,
            "subject_id": core_subject.id,
            "weekly_hours": 0,
        },
    )

    assert response.status_code == 400


def test_update_hours(client, grade_group, core_subject):
    entry_id = client.post(
        "/curriculum-entries",
        json={
            "grade_group_id": grade_group.id,
            "subject_id": core_subject.id,
            "weekly_hours": 10,
        },
    ).json()["id"]

    response = client.patch(f"/curriculum-entries/{entry_id}", json={"weekly_hours": 12})

    assert response.status_code == 200
    assert response.json()["weekly_hours"] == 12


def test_update_beyond_total_rejected(client, grade_group, core_subject):
    entry_id = client.post(
        "/curriculum-entries",
        json={
            "grade_group_id": grade_group.id,
            "subject_id": core_subject.id,
            "weekly_hours": 10,
        },
    ).json()["id"]

    response = client.patch(f"/curriculum-entries/{entry_id}", json={"weekly_hours": 41})

    assert response.status_code == 400


def test_get_missing_returns_404(client):
    assert client.get("/curriculum-entries/999999").status_code == 404


def test_delete_entry(client, grade_group, core_subject):
    entry_id = client.post(
        "/curriculum-entries",
        json={
            "grade_group_id": grade_group.id,
            "subject_id": core_subject.id,
            "weekly_hours": 10,
        },
    ).json()["id"]

    assert client.delete(f"/curriculum-entries/{entry_id}").status_code == 204
    assert client.get(f"/curriculum-entries/{entry_id}").status_code == 404
