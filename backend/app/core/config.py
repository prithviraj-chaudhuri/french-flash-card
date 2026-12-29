from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# The repository root. In Docker the file is absent and Compose sets the environment.
ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    database_url: str | None = None
    notion_api_key: SecretStr | None = None
    notion_database_id: str | None = None
    cors_origins: list[str] = ["http://localhost:5173"]
    secret_key: SecretStr | None = None
    access_token_expire_minutes: int = 30


@lru_cache
def get_settings() -> Settings:
    return Settings()
