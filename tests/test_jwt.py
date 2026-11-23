from app.security import create_access_token
from app.security import (
    create_access_token,
    decode_access_token,
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    

)
from datetime import datetime , timedelta , timezone
from jwt.exceptions import InvalidTokenError

import pytest
import jwt
import os

def test_create_access_token():
    token = create_access_token(user_id=1)

    data = jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM],

    )
    assert isinstance(token, str)
    assert len(token) > 0

    assert data["sub"] == "1"
    assert "exp" in data

def test_decode_access_token_success():
    token = create_access_token(user_id = 10)

    result = decode_access_token(token)

    assert result == 10

def test_decode_access_token_invalid_signature():
    invalid_token = jwt.encode(
        {
            "sub" : "10",
            "exp" : datetime.now(timezone.utc) + timedelta(minutes=1)
        },
        "another-secret-key",
        algorithm="HS256"
 
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(invalid_token)

def test_decode_access_token_missing_sub():
    token = jwt.encode(
            {
                "sub" : "abc",
                "exp" : datetime.now(timezone.utc) + timedelta(minutes=1),
            },
            key = JWT_SECRET_KEY,
            algorithm = JWT_ALGORITHM
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)

def test_decode_access_token_expired():
    expired_token = jwt.encode(
        {
            "sub" : "10",
            "exp" : datetime.now(timezone.utc) - timedelta(minutes=1)

        },
        JWT_SECRET_KEY,
        algorithm = JWT_ALGORITHM
    
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(expired_token)

def test_decode_access_token_invalid_user_id():
    token = jwt.encode(
        {
            "sub" : "abc",
            "exp" : datetime.now(timezone.utc) + timedelta(minutes = 30)
        },
        key = JWT_SECRET_KEY,
        algorithm = JWT_ALGORITHM

    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)

