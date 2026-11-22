def test_register_success(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "student@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == "student@example.com"
    assert data["id"] is not None
    assert "password" not in data
    assert "hashed_password" not in data

def test_register_duplicate_email(client):
    response1 = client.post(
        "/auth/register",
        json = {
            "email" : "student@example.com",
           "password" : "password123",
 
            }
    )

    assert response1.status_code == 201

    response2 = client.post(
        "/auth/register",
        json = {
            "email" : "student@example.com",
            "password" : "password"
        }
    )

    assert response2.status_code == 409
    assert response2.json() == {
        "detail": "邮箱已被注册"
    }

def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json = {
            "email" : "student",
            "password" : "password123"

        }
    )

    assert response.status_code == 422