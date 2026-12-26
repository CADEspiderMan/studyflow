from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from app.models import Base
from app.database import DATABASE_URL
from alembic import context

from pathlib import Path
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

from sqlalchemy import create_engine, pool

from app.models import Base

import os

target_metadata = Base.metadata
def get_database_url() -> str:
    options = context.get_x_argument(as_dictionary=True)
    environment = options.get("env", "dev")

    if environment not in ("dev", "test", "docker"):
        raise ValueError("数据库环境不合法")

    if environment == "docker":
        database_url = os.getenv("DATABASE_URL")
    else:
        root = Path(__file__).resolve().parent.parent

        env_file = (
            root / ".env.test"
            if environment == "test"
            else root / ".env"
        )

        database_url = dotenv_values(env_file).get(
            "DATABASE_URL"
        )

    if not database_url:
        raise RuntimeError("缺少 DATABASE_URL")

    parsed_url = make_url(database_url)

    expected_database = (
        "studyflow_test"
        if environment == "test"
        else "studyflow_dev"
    )

    if parsed_url.database != expected_database:
        raise RuntimeError("目标数据库名称不正确")

    if environment == "docker" and parsed_url.host != "db":
        raise RuntimeError("Docker 数据库地址必须为 db")

    return database_url

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

config.set_main_option("sqlalchemy.url" , DATABASE_URL)
# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    connectable = create_engine(
        get_database_url(),
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()