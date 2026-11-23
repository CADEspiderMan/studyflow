from app.schemas import UserCreate , UserOut , LoginRequest , TokenResponse
from pydantic import ValidationError
from datetime import datetime , timezone
import pytest

def test_user_create_valid():
    user = UserCreate(
        email = "student@example.com",
        password = "password123",
    )

    assert user.email == "student@example.com"
    assert user.password == "password123"

def test_user_create_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            email="invalid-email",
            password="securePassword123",
        )

def test_user_short_password():
    with pytest.raises(ValidationError):
        UserCreate(
            email = "student@example.com",
            password = "pass"
        )

def test_user_long_password():
    with pytest.raises(ValidationError):
        UserCreate(
            email="student@example.com",
            password="a" * 129,
        )

def test_user_out_no_password():
    user = UserOut(
        id = 1,
        email = "student@example.com",
        is_active = True,
    created_at = datetime.now(timezone.utc)
    )

    result = user.model_dump()

    assert "password" not in result

    assert "hashed_password" not in result

def test_login_request_valid():
    login_request = LoginRequest(
        email="student@example.com",
        password="securePassword123",
    )

    assert login_request.email == "student@example.com"
    assert login_request.password == "securePassword123"

def test_login_request_invalid_email():
    with pytest.raises(ValidationError):
        LoginRequest(
            email="invalid_email",
            password="securePassword123",

        )

def test_token_response():
    token = TokenResponse(
        access_token = "fake_token_for_test",
        token_type = "bearer",
    )

    assert token.access_token == "fake_token_for_test"
    assert token.token_type == "bearer"

