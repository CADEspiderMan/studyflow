from pathlib import Path
from dotenv import load_dotenv
import pytest
import os
from dotenv import dotenv_values
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

ROOT = Path(__file__).resolve().parents[1]


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env.test" , override = True)
print("测试环境文件是否存在：",
      (BASE_DIR / ".env.test").is_file())

print("当前加载的数据库地址：",
      os.getenv("DATABASE_URL", "").split("@")[-1])
from sqlalchemy.engine import make_url

db_url = os.getenv("DATABASE_URL")

if not db_url:
    raise RuntimeError("没有加载 DATABASE_URL")

url = make_url(db_url)

print("\n========== 测试数据库配置 ==========")
print("Host:", url.host)
print("Database:", url.database)
print("Username:", url.username)
print("Password loaded:", bool(url.password))
print("====================================\n")

from app.database import get_db
from app.main import app

@pytest.fixture(scope="session")
def test_engine():
    database_url = dotenv_values(
        ROOT / ".env.test"
    ).get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("未找到测试数据库配置")

    if make_url(database_url).database != "studyflow_test":
        raise RuntimeError("拒绝连接非 studyflow_test 数据库")

    engine = create_engine(database_url)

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
