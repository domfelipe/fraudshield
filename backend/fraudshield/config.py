from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str = "postgresql+asyncpg://fraudshield:fraudshield_dev@localhost:5432/fraudshield"
    REDIS_URL: str = "redis://localhost:6379/0"
    JWT_SECRET: str = "dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    API_KEY: str = "dev-api-key"
    ALERT_THRESHOLD: int = 70
    CORS_ORIGINS: List[str] = ["http://localhost:5173"]


settings = Settings()
