from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://postgres:postpgadmin@localhost:5432/postgres"
    database_schema: str = "prja"
    llm_provider: str = "groq"
    llm_model: str = "openai/gpt-oss-120b"
    llm_max_tokens: int = 1000
    openai_api_key: str | None = None
    groq_api_key: str | None = None
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", extra="ignore", case_sensitive=False)

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()
