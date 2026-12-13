from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    groq_api_key: str = Field(validation_alias="GROQ_API_KEY")
    model_name: str = Field(
        default="openai/gpt-oss-120b",
        validation_alias="GROQ_MODEL",
    )
    max_output_tokens: int = Field(
        default=2048,
        ge=1,
        validation_alias="MAX_OUTPUT_TOKENS",
    )

    @field_validator("groq_api_key")
    @classmethod
    def require_groq_api_key(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("GROQ_API_KEY must be set and non-empty")
        return value


settings = Settings()
