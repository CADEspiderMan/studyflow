from app.services.service import register_user_service  , login_user_service
from app.security import verify_password , hash_password , decode_access_token
from unittest.mock import MagicMock, patch
from app.schemas import UserCreate , LoginRequest
import pytest
from sqlalchemy.exc import IntegrityError
from app.exceptions import UserAlreadyExistsError , InvalidCredentialsError , InactiveUserError
from app.repository import create_user

def register_user_success(db_session):
    payload = UserCreate(
        username = "testuser",
        email = "testuser@example.com",
        password = "password123"
    
    )

    user = register_user_success(db_session)

    assert user.id is not None
    assert user.email == payload.email
    assert user.hashed_password != payload.password

    assert verify_password(
        payload.password,
        user.hashed_password,
    ) is True

def test_register_user_duplicate_email(db_session):
    payload = UserCreate(
        username = "testuser",
        email = "testuser@example.com",
        password = "password123"
    )

    register_user_service(db_session , payload)
    with pytest.raises(UserAlreadyExistsError):
        register_user_service(db_session , payload)

def test_register_user_rollback_on_error():
    db = MagicMock()

    payload = UserCreate(
        email="testuser@example.com",
        password="password123",
    )

    with patch("app.services.service.get_user_by_email") as mock_get:
        with patch("app.services.service.create_user") as mock_create:

            mock_get.return_value = None

            mock_create.side_effect = RuntimeError(
                "数据库连接失败"
            )

            with pytest.raises(RuntimeError):
                register_user_service(db, payload)

            db.rollback.assert_called_once()
            db.commit.assert_not_called()
            mock_create.assert_called_once()

def login_success(db_session):
    password = "password123"
    hashed_password = hash_password(password)

    user = create_user(
        db_session,
        email = "Cade@example.com",
        hashed_password = hashed_password
        )

    payload = LoginRequest(
        email = "Cade@example.com",
        password = password
    )

    result = login_user_service(db_session , payload)

    assert result.token_type == "bearer"
    assert isinstance(result.access_token , str)

    assert decode_access_token == user.id

##用户密码错误
def test_login_wrong_password(db_session):
    hashed_password = hash_password("password123")

    create_user(
        db_session,
        email = "Cade@example.com",
        hashed_password = hashed_password
    )

    payload = LoginRequest(
        email = "Cade@example.com",
        password = "wrongpassword"
    )

    with pytest.raises(InvalidCredentialsError):
        login_user_service(db_session , payload)

##用户不存在
def test_login_users_not_found(db_session):

    payload = LoginRequest(
        email = "notfound@example.com",
        password = "password123"
    )

    with pytest.raises(InvalidCredentialsError):
        login_user_service(db_session , payload)

##用户已经停用
def test_login_inactive_users(db_session):

    password = "password123"
    hashed_password = hash_password(password)

    user = create_user(
        db_session,
        email = "Cade@example.com",
        hashed_password = hashed_password
    )

    user.is_active = False

    db_session.commit()
    payload = LoginRequest(
        email = "Cade@example.com",
        password = "password123"
    )

    with pytest.raises(InvalidCredentialsError):
        login_user_service(db_session , payload)