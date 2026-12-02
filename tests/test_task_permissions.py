def test_user_cannot_read_other_users_task(client):
    register_A = client.post(
        "/auth/register",
        json = {
            "email" : "Cade@example.com",
            "password" : "password123"
        }
    )
    assert register_A.status_code == 201

    response_A = client.post(
        "/auth/login",
        json = {
            "email" : "Cade@example.com",
            "password" : "password123",
        }

    )
    assert response_A.status_code == 200

    token_A = response_A.json()["access_token"]

    created_task = client.post(
        "/tasks/",
        headers={
            "Authorization": f"Bearer {token_A}",
        },
        json={
            "title": "学习 Python",
            "priority": "high",
        },
    )

    assert created_task.status_code == 201

    task_id = created_task.json()["id"]

    register_B = client.post(
        "/auth/register",
        json = {
            "email" : "Jordan@example.com",
            "password" : "password123"
        }
    )

    assert register_B.status_code == 201
    response_B = client.post(
        "/auth/login",
        json = {
            "email" : "Jordan@example.com",
            "password" : "password123",
        }
    )

    token_B = response_B.json()["access_token"]

    response = client.get(
        f"/tasks/{task_id}",
        headers = {
            "Authorization" : f"Bearer {token_B}"
        },
    )

    assert response.status_code == 404

def test_user_cannot_update_other_users_task(client):
    register_A = client.post(
            "/auth/register",
            json = {
                "email" : "Cade@example.com",
                "password" : "password123"
            }
        )
    assert register_A.status_code == 201
        
    response_A = client.post(
        "/auth/login",
        json = {
            "email" : "Cade@example.com",
            "password" : "password123",
        }
    
    )
    assert response_A.status_code == 200

    token_A = response_A.json()["access_token"]

    created_task = client.post(
        "/tasks/",
        headers={
            "Authorization": f"Bearer {token_A}",
        },
        json={
            "title": "学习 Python",
            "priority": "high",
        },
    )

    assert created_task.status_code == 201

    task_id = created_task.json()["id"]
    
    
    register_B = client.post(
        "/auth/register",
        json = {
            "email" : "Jordan@example.com",
            "password" : "password123"
        }
    )

    response_B = client.post(
        "/auth/login",
        json = {
            "email" : "Jordan@example.com",
            "password" : "password123"
        }
    )

    token_B = response_B.json()["access_token"]
    
    assert register_B.status_code == 201

    response = client.patch(
        f"/tasks/{task_id}",
        headers = {
            "Authorization" : f"Bearer {token_B}"
        },
        json = {
            "title" : "FastAPI",
            "description" : "学习FastAPI",
            "priority" : "high",
        }
    )

    assert response.status_code == 404

    check = client.get(
        f"/tasks/{task_id}",
        headers = {
            "Authorization" : f"Bearer {token_A}"
        },
    )

    assert check.status_code == 200
    assert check.json()["title"] == "学习 Python"
    
def test_user_cannot_delete_other_users_task(client):
    register_A = client.post(
                "/auth/register",
                json = {
                    "email" : "Cade@example.com",
                    "password" : "password123"
                }
            )
    assert register_A.status_code == 201
            
    response_A = client.post(
        "/auth/login",
        json = {
            "email" : "Cade@example.com",
            "password" : "password123",
        }
        
    )
        
    assert response_A.status_code == 200

    token_A = response_A.json()["access_token"]

    created_task = client.post(
        "/tasks/",
        headers={
            "Authorization": f"Bearer {token_A}",
        },
        json={
            "title": "学习 Python",
            "priority": "high",
        },
    )

    assert created_task.status_code == 201

    task_id = created_task.json()["id"]
        
    register_B = client.post(
        "/auth/register",
        json = {
            "email" : "Jordan@example.com",
            "password" : "password123"
        }
    )
    
    response_B = client.post(
        "/auth/login",
        json = {
            "email" : "Jordan@example.com",
            "password" : "password123"
        }
    )
    
    token_B = response_B.json()["access_token"]
        
    assert register_B.status_code == 201
    
    response = client.delete(
        f"/tasks/{task_id}",
        headers = {
            "Authorization" : f"Bearer {token_B}"
        }
    )
    
    assert response.status_code == 404

    check = client.get(
        f"/tasks/{task_id}",
        headers = {
            "Authorization" : f"Bearer {token_A}"
        },
    )

    assert check.status_code == 200
    assert check.json()["title"] == "学习 Python"

def test_task_list_isolated_by_user(client):
    register_A = client.post(
        "/auth/register",
        json = {
            "email" : "Cade@example.com",
            "password" : "password123"
        }
    )
    assert register_A.status_code == 201

    response_A = client.post(
        "/auth/login",
        json = {
            "email" : "Cade@example.com",
            "password" : "password123",
        }
    )

    assert response_A.status_code == 200

    user_A_id = register_A.json()["id"]
    token_A = response_A.json()["access_token"]

    headers_A = {
        "Authorization" : f"Bearer {token_A}"
    }

    task_1 = client.post(
        "/tasks/",
        headers = headers_A,
        json = {
            "title" : "学习Python"
        }
    )
    assert task_1.status_code == 201

    task_2 = client.post(
        "/tasks/",
        headers = headers_A,
        json = {
            "title" : "学习英语",
        }
    )
    assert task_2.status_code == 201

    assert task_1.json()["id"] != task_2.json()["id"]

    register_B = client.post(
        "/auth/register",
        json = {
            "email" : "Jordan@example.com",
            "password" : "password456"
        }
    )
    assert register_B.status_code == 201

    response_B = client.post(
        "/auth/login",
        json = {
            "email" : "Jordan@example.com",
            "password" : "password456",
        }
    )

    token_B = response_B.json()["access_token"]

    task_B = client.post(
        "/tasks/",
        headers = {
            "Authorization" : f"Bearer {token_B}"
        },
        json = {
            "title" : "学习FastAPI",
        }
    )
    assert task_B.status_code == 201

    response = client.get(
        "/tasks/",
        headers = {
            "Authorization" : f"Bearer {token_A}"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert len(data["items"]) == 2

    assert all(
        task["user_id"] == user_A_id
        for task in data["items"]
    )

def test_create_task_without_token(client):
    response = client.post(
        "/tasks/",
        json={"title": "未登录创建"},
    )

    assert response.status_code == 401