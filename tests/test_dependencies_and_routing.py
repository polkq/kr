def test_users_me_returns_current_user(client):
    response = client.get(
        "/users/me",
        headers={"X-User-Id": "10", "X-User-Role": "user"},
    )
    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_missing_user_id_returns_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_regular_user_cannot_access_admin_stats(client):
    response = client.get(
        "/admin/stats",
        headers={"X-User-Id": "10", "X-User-Role": "user"},
    )
    assert response.status_code == 403


def test_admin_gets_stats(client):
    client.post(
        "/tasks",
        headers={"X-User-Id": "1", "X-User-Role": "user"},
        json={"title": "Task one", "status": "todo", "priority": 1},
    )
    client.post(
        "/tasks",
        headers={"X-User-Id": "2", "X-User-Role": "user"},
        json={"title": "Task two", "status": "done", "priority": 2},
    )

    response = client.get(
        "/admin/stats",
        headers={"X-User-Id": "99", "X-User-Role": "admin"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_foreign_task(client):
    create = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "Foreign task", "status": "todo", "priority": 1},
    )
    task_id = create.json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client):
    create = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "Admin delete", "status": "todo", "priority": 1},
    )
    task_id = create.json()["id"]

    response = client.delete(
        f"/admin/tasks/{task_id}",
        headers={"X-User-Id": "1", "X-User-Role": "admin"},
    )
    assert response.status_code == 204

    get_response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert get_response.status_code == 404


def test_openapi_tags_grouped(client):
    schema = client.get("/openapi.json").json()
    tags = {op.get("tags", [None])[0] for path in schema["paths"].values() for op in path.values()}
    assert {"tasks", "users", "admin"}.issubset(tags)
