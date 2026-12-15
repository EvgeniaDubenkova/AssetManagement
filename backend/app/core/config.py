import os
from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    PROJECT_NAME: str = "Інформаційна система управління майном підприємства з інтеграцією MCP-сервера"
    API_V1_STR: str = "/api"

    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'data.db'}"

    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production-12345")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    FIRST_ADMIN_PASSWORD: str = "admin123"

    class Config:
        case_sensitive = True


settings = Settings()
