from pathlib import Path

from sqlalchemy.engine import make_url

from app.core.config import Settings, settings


def test_database_url_loaded(monkeypatch):
    env_file = Path(__file__).resolve().parents[1] / ".env.test"
    monkeypatch.delenv("DATABASE_URL", raising=False)
    test_settings = Settings(_env_file=env_file)

    assert make_url(test_settings.database_url).database == "studyflow_test"

def test_jwt_settings():
    assert isinstance(settings.jwt_secret_key , str)
    assert settings.jwt_algorithm == "HS256"
    assert isinstance(settings.access_token_expire_minutes , int)
