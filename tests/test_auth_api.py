from app.security import decode_access_token
from app.repository import get_user_by_email
from app.services.service import create_access_token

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

def test_login_success(client):
    registered = client.post(
        "/auth/register",
        json = {
            "email" : "cade@example.com",
            "password" : "password123"
        },
    )

    assert registered.status_code == 201

    response = client.post(
        "/auth/login",
        json = {
            "email" : "cade@example.com",
            "password" : "password123"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str)
    assert len(data["access_token"]) > 0

    assert decode_access_token(
        data["access_token"]
    ) == registered.json()["id"]

def test_login_wrong_password(client):
    registered = client.post(
        "/auth/register",
        json = {
            "email" : "cade@example.com",
            "password" : "password123"
        },
    )

    assert registered.status_code == 201

    response = client.post(
    "/auth/login",
    json = {
        "email" : "cade@example.com",
        "password" : "password456"
    },
    )

    assert response.status_code == 401

    data = response.json()

    assert data["detail"] == "邮箱或密码错误"

def test_login_user_not_found(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "notfound@example.com",
            "password": "password123",
        },
    )

    assert response.json()["detail"] == "邮箱或密码错误"

def test_login_inactive_user(client , db_session):
    registered = client.post(
        "/auth/register",
        json={
            "email": "cade@example.com",
            "password": "password123",
        },
    )

    assert registered.status_code == 201

    user = get_user_by_email(
        db_session,
        "cade@example.com"
        )

    user.is_active = False

    db_session.flush()

    assert user is not None

    response = client.post(
        "/auth/login",
        json={
            "email": "cade@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "邮箱或密码错误"

def test_get_me_success(client):
    registered = client.post(
        "/auth/register",
        json = {
            "email" : "student@example.com",
            "password" : "password123"
            }
    )

    assert registered.status_code == 201

    login_response = client.post(
        "/auth/login",
        json = {
            "email" : "student@example.com",
            "password" : "password123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    #使用 Token 请求 /auth/me
    response = client.get(
        "/auth/me",
        headers = {
            "Authorization" : f"Bearer {token}"
        },
    )#浏览器在请求头中携带登录凭证

    assert response.status_code == 200
    assert response.json()["id"] == registered.json()['id']
    assert response.json()["email"] == "student@example.com"
    assert "hashed_password" not in response.json()

def test_get_me_to_token(client):
    response = client.get(
        "/auth/me"
    )

    assert response.status_code == 401
    assert response.headers.get("WWW-Authenticate") == "Bearer"

def test_get_me_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers = {
            "Authorization" : "Bearer invalid-token"
        }

    )
    assert response.status_code == 401

def test_get_me_wrong_id_token(client):
    response = client.get(
        "/auth/me",
        headers = {
            "Authorization" : "Bearer"
        }
    )

    token = create_access_token(user_id = 999999)

    response.json()["token"] = token

    assert response.status_code == 401

def test_get_me_inactive_user(client , db_session):
    resgistered = client.post(
        "/auth/register",
        json = {
            "email" : "student@example.com",
            "password" : "password123"
        }
    )

    assert resgistered.status_code == 201

    user = get_user_by_email(db_session , "student@example.com")

    user.is_active = False
    token = create_access_token(user_id = user.id)

    db_session.flush()

    response = client.get(
        "/auth/me",
        headers = {
            "Authorization" : f"Bearer {token}"
        },
    )

    assert response.status_code == 401

