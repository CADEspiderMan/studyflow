def register_and_login(client, email):
    payload = {
        "email": email,
        "password": "password123"
    }

    response = client.post("/auth/register", json=payload)
    assert response.status_code == 201

    response = client.post("/auth/login", json=payload)
    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}

def test_get_tasks_pagination(client , auth_headers):
    
    for i in range(1, 4):
        response = client.post(
            "/tasks/",
            headers = auth_headers,
            json={"title": f"API Task {i}"},
        )
        assert response.status_code == 201

    response = client.get(
        "/tasks/",
        headers =auth_headers,
        params={"skip": 1, "limit": 1},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert data["skip"] == 1
    assert data["limit"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "API Task 2"

def test_get_tasks_default(client , auth_headers):
    response = client.post(
        "/tasks/",
        headers =auth_headers,
        json={"title": "API Task 1"},
    )
    assert response.status_code == 201

    response = client.get("/tasks/"  , headers =auth_headers)

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 1
    assert data["skip"] == 0
    assert data["limit"] == 10
    assert len(data["items"]) == 1

def test_get_tasks_filter_priority(client , auth_headers):
    response1 = client.post(
        "/tasks/",
        headers =auth_headers,
        json={"title": "API Task 1", "priority": "high"},
    )

    response2 = client.post(
        "/tasks/",
        headers =auth_headers,
        json={"title": "API Task 2", "priority": "low"},
    )

    response3 = client.post(
        "/tasks/",
        headers =auth_headers,
        json={"title": "API Task 3", "priority": "high"},
    )

    response = client.get(
        "/tasks/",
        headers =auth_headers,
        params ={"priority" : "high"}
    )
    
    assert response1.status_code == 201

    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2

def test_tasks_invalid_limit(client , auth_headers):
    response = client.get(
        "/tasks/",
        headers =auth_headers,
        params = {"limit" : 0}
    )

    assert response.status_code == 422

def test_get_task_by_id_success(client , auth_headers):
    response = client.post(
        "/tasks/",
        headers =auth_headers,
        json = {
            "title" : "Day5 API Find"
        },
    )

    assert response.status_code == 201

    task_id = response.json()["id"]

    response = client.get(f"/tasks/{task_id}", headers =auth_headers)

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == task_id

    assert data["title"] == "Day5 API Find"

def test_get_task_by_id_not_found(client , auth_headers):
    response = client.get("/tasks/0",headers =auth_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "任务不存在"

def test_patch_task_status(client , auth_headers):
    created = client.post(
        "/tasks/",
        headers =auth_headers,
        json={"title": "Original Task"},
    )

    assert created.status_code == 201

    task_id = created.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        headers =auth_headers,
        json={"status": "done"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == "Original Task"
    assert data["status"] == "done"

def test_patch_title_priority(client , auth_headers):
    created = client.post(
        "/tasks/",
        headers =auth_headers,
        json={"title": "Original Task" , "priority" : "high"},
    )
    assert created.status_code == 201

    task_id = created.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        headers =auth_headers,
        json={"title": "Updated Task", "priority": "low"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Updated Task"
    assert data["priority"] == "low"

def test_patch_task_not_found(client , auth_headers):
    created = client.post(
        "/tasks/",
        headers =auth_headers,
        json = {"title" : "Original Task" , "id" : 2}
    )

    response = client.patch(
        f"/tasks/9999999",
        headers =auth_headers,
        json = {"title" : "Updated Task"}
    )

    assert response.status_code == 404

def test_patch_task_invalid_title(client , auth_headers):
    created = client.post(
        "/tasks/",
        headers =auth_headers,
        json = {"title" : "Original Task" }
    )

    task_id = created.json()["id"]
    
    response = client.patch(
        f"/tasks/None",
        headers =auth_headers,
        json = {"title" : None}
    )

    assert response.status_code == 422

def test_patch_task_clear_description(client , auth_headers):
    created = client.post(
        "/tasks/",
        headers =auth_headers,
        json = {"title" : "Original Task" , "description" : "This is a description."}
    )

    task_id = created.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        headers =auth_headers,
        json = {"description" : None}
    )

    assert response.status_code == 200
    assert response.json()["description"] is None

def test_delete_task_success(client , auth_headers):
    created = client.post(
        "/tasks/",
        headers =auth_headers,
        json = {"title" : "Original Task"}
    )

    task_id = created.json()["id"]
    assert created.status_code == 201

    deleted = client.delete(
        f"/tasks/{task_id}",
        headers =auth_headers,
        params = {"task_id" : task_id}
    )

    assert deleted.status_code == 204
    assert deleted.content == b""
    response = client.get(f"/tasks/{task_id}", headers =auth_headers)
    assert response.status_code == 404

def test_delete_task_not_found(client , auth_headers):
    response = client.delete("/tasks/999999999", headers =auth_headers)

    assert response.status_code == 404

def test_global_handler_get_not_found(client , auth_headers):
    response = client.get("/tasks/0" , headers =auth_headers)

    assert response.status_code == 404
    assert response.json() == {
        "detail": "任务不存在"
    }

def test_global_handler_patch_not_found(client , auth_headers):
    response = client.patch(
        "/tasks/0",
        headers =auth_headers,
        json = {"status" : "done"}
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail" : "任务不存在"
    }

def test_global_handler_delete_not_found(client , auth_headers):
    response = client.delete(
        "/tasks/0",
        headers =auth_headers
    )
    assert response.status_code == 404
    assert response.json() == {
            "detail" : "任务不存在"
        }

def test_create_task_with_authenticated_user(client , auth_headers):
    register = client.post(
        "/auth/register",
        headers =auth_headers,
        json = {
            "email" : "student@example.com",
            "password" : "password123"
        }
    )
    assert register.status_code == 201

    login = client.post(
        "/auth/login",
        headers =auth_headers,
        json = {
            "email" : "student@example.com",
            "password" : "password123"
        }
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.post(
        "/tasks/",
        headers = {
            "Authorization" : f"Bearer {token}"
        },
        json = {
            "title" : "学习FastAPI",
            "priority" : "high",
        }
    )

    assert response.status_code == 201

    assert response.json()["user_id"] == register.json()["id"]

def test_task_different_user(client):
    registerA = client.post(
        "/auth/register",
        json = {
            "email" : "student1@example.com",
            "password" : "password123"

        }
    )

    assert registerA.status_code == 201

    loginA = client.post(
        "/auth/login",
        json = {
            "email" : "student1@example.com",
            "password" : "password123"
        }
    )
    assert loginA.status_code == 200

    tokenA = loginA.json()["access_token"]
    header_A = {
         "Authorization" : f"Bearer {tokenA}"
    }
    
    response1 = client.post(
        "/tasks",
        headers = header_A,
        json = {
            "title" : "Task A1",
            "status" : "done"
        }
    )
    assert response1.status_code == 201

    response2 = client.post(
        "/tasks/",
        headers = header_A,
       json = {
            "title" : "Task A2",
            "status" : "todo"
        }
    )
    assert response2.status_code == 201

    registerB = client.post(
        "/auth/register",
        json = {
            "email" : "userB@example.com",
            "password" : "password123"

        }
    )
    assert registerB.status_code == 201
    loginB = client.post(
        "/auth/login",
        json = {
            "email" : "userB@example.com",
            "password" : "password123"

        }
    )
    assert loginB.status_code == 200
    tokenB = loginB.json()["access_token"]

    responseB = client.post(
        "/tasks",
        headers = {
            "Authorization" : f"Bearer {tokenB}"
        },
        json = {
            "title" : "Task B1",
            "status" : "done"
        }
    )
    assert responseB.status_code == 201

    response = client.get(
        "/tasks/stats",
        headers = header_A
    )
    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert data["done"] == 1
    assert data["todo"] == 1
    assert data["completion_rate"] == 50.0