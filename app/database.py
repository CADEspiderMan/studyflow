import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings

load_dotenv()
DATABASE_URL = settings.database_url

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping = True,
    )

SessionLocal = sessionmaker(bind = engine)

def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

