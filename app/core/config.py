from pathlib import Path
from pydantic_settings import BaseSettings , SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    database_url : str
    jwt_secret_key : str
    jwt_algorithm : str = "HS256"
    access_token_expire_minutes : int = 30

    ai_api_key : str = ""
    ai_base_url : str = "https://api.deepseek.com"
    ai_model : str = "deepseek-flash"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra = "ignore",
    )


settings = Settings()