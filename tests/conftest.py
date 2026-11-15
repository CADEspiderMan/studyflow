from pathlib import Path

import pytest
from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session


ROOT = Path(__file__).resolve().parents[1]

TEST_DATABASE_URL = dotenv_values(
    ROOT / ".env.test"
).get("DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("未找到测试数据库配置")

if make_url(TEST_DATABASE_URL).database != "studyflow_test":
    raise RuntimeError("拒绝连接非 studyflow_test 数据库")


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
        transaction.rollback
        connection.close()
