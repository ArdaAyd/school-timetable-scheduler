"""Application settings, loaded from environment variables / .env file."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Okul Ders Programi API"
    database_url: str = "postgresql+psycopg://scheduler:scheduler@localhost:5432/scheduler"


settings = Settings()
