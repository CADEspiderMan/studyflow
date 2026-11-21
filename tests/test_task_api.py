def test_get_tasks_pagination(client):
    for i in range(1, 4):
        response = client.post(
            "/tasks/",
            json={"title": f"API Task {i}"},
        )
        assert response.status_code == 201

    response = client.get(
        "/tasks/",
        params={"skip": 1, "limit": 1},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert data["skip"] == 1
    assert data["limit"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "API Task 2"

def test_get_tasks_default(client):
    response = client.post(
        "/tasks/",
        json={"title": "API Task 1"},
    )
    assert response.status_code == 201

    response = client.get("/tasks/")

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 1
    assert data["skip"] == 0
    assert data["limit"] == 10
    assert len(data["items"]) == 1

def test_get_tasks_filter_priority(client):
    response1 = client.post(
        "/tasks/",
        json={"title": "API Task 1", "priority": "high"},
    )

    response2 = client.post(
        "/tasks/",
        json={"title": "API Task 2", "priority": "low"},
    )

    response3 = client.post(
        "/tasks/",
        json={"title": "API Task 3", "priority": "high"},
    )

    response = client.get(
        "/tasks/",
        params ={"priority" : "high"}
    )
    
    assert response1.status_code == 201

    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2

def test_tasks_invalid_limit(client):
    response = client.get(
        "/tasks/",
        params = {"limit" : 0}
    )

    assert response.status_code == 422

def test_get_task_by_id_success(client):
    response = client.post(
        "/tasks/",
        json = {
            "title" : "Day5 API Find"
        },
    )

    assert response.status_code == 201

    task_id = response.json()["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == task_id

    assert data["title"] == "Day5 API Find"

def test_get_task_by_id_not_found(client):
    response = client.get("/tasks/0")

    assert response.status_code == 404
    assert response.json()["detail"] == "任务不存在"

def test_patch_task_status(client):
    created = client.post(
        "/tasks/",
        json={"title": "Original Task"},
    )

    assert created.status_code == 201

    task_id = created.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        json={"status": "done"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == "Original Task"
    assert data["status"] == "done"

def test_patch_title_priority(client):
    created = client.post(
        "/tasks/",
        json={"title": "Original Task" , "priority" : "high"},
    )
    assert created.status_code == 201

    task_id = created.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        json={"title": "Updated Task", "priority": "low"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Updated Task"
    assert data["priority"] == "low"

def test_patch_task_not_found(client):
    created = client.post(
        "/tasks/",
        json = {"title" : "Original Task" , "id" : 2}
    )

    response = client.patch(
        f"/tasks/9999999",
        json = {"title" : "Updated Task"}
    )

    assert response.status_code == 404

def test_patch_task_invalid_title(client):
    created = client.post(
        "/tasks/",
        json = {"title" : "Original Task" }
    )

    task_id = created.json()["id"]
    
    response = client.patch(
        f"/tasks/None",
        json = {"title" : None}
    )

    assert response.status_code == 422

def test_patch_task_clear_description(client):
    created = client.post(
        "/tasks/",
        json = {"title" : "Original Task" , "description" : "This is a description."}
    )

    task_id = created.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        json = {"description" : None}
    )

    assert response.status_code == 200
    assert response.json()["description"] is None

def test_delete_task_success(client):
    created = client.post(
        "/tasks/",
        json = {"title" : "Original Task"}
    )

    task_id = created.json()["id"]
    assert created.status_code == 201

    deleted = client.delete(
        f"/tasks/{task_id}",
        params = {"task_id" : task_id}
    )

    assert deleted.status_code == 204
    assert deleted.content == b""
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 404

def test_delete_task_not_found(client):
    response = client.delete("/tasks/999999999")

    assert response.status_code == 404

def test_global_handler_get_not_found(client):
    response = client.get("/tasks/0")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "任务不存在"
    }

def test_global_handler_patch_not_found(client):
    response = client.patch(
        "/tasks/0",
        json = {"status" : "done"}
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail" : "任务不存在"
    }

def test_global_handler_delete_not_found(client):
    response = client.delete(
        "/tasks/0",
    )
    assert response.status_code == 404
    assert response.json() == {
            "detail" : "任务不存在"
        }
    