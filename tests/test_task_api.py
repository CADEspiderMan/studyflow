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
