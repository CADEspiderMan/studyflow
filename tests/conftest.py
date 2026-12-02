from pathlib import Path

import pytest
from dotenv import dotenv_values, load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

TEST_ENV_FILE = Path(__file__).resolve().parents[1] / ".env.test"
TEST_DATABASE_URL = dotenv_values(TEST_ENV_FILE).get("DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("未找到测试数据库配置")

if make_url(TEST_DATABASE_URL).database != "studyflow_test":
    raise RuntimeError("测试只能连接 studyflow_test 数据库")

load_dotenv(TEST_ENV_FILE, override=True)

from app.database import get_db
from app.main import app
from app.repository import create_user


@pytest.fixture(scope="session")
def test_engine():
    engine = create_engine(TEST_DATABASE_URL)

    yield engine

    engine.dispose()

@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind = connection,
        join_transaction_mode = "create_savepoint"
    )

    try:
        yield session

    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)

@pytest.fixture
def test_user(db_session):
    user = create_user(
        db_session,
        email = "testuser@example.com",
        hashed_password = "fake_hash_for_test",
    )

    return user

@pytest.fixture
def auth_headers(client):
    registered = client.post(
        "/auth/register",
        json = {
            "email" : "api@example.com",
            "password" : "password123"
        },
    )
    assert registered.status_code == 201

    login = client.post(
        "/auth/login",
        json = {
            "email" : "api@example.com",
            "password" : "password123"
        },
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    return {"Authorization" : f"Bearer {token}"}
