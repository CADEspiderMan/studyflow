from app.service import register_user_service 
from app.security import verify_password
from unittest.mock import MagicMock, patch
from app.schemas import UserCreate 
import pytest
from sqlalchemy.exc import IntegrityError
from app.exceptions import UserAlreadyExistsError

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

    with patch("app.service.get_user_by_email") as mock_get:
        with patch("app.service.create_user") as mock_create:

            mock_get.return_value = None

            mock_create.side_effect = RuntimeError(
                "数据库连接失败"
            )

            with pytest.raises(RuntimeError):
                register_user_service(db, payload)

            db.rollback.assert_called_once()
            db.commit.assert_not_called()
            mock_create.assert_called_once()




    
