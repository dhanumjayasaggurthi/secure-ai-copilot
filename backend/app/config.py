from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    app_name: str = "Secure AI Software Project Copilot"
    api_prefix: str = "/api/v1"
    database_url: str = "postgresql+asyncpg://copilot:copilot@localhost:5432/copilot"

    jwt_secret: str = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = Field(default=60, ge=5, le=1440)

    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    model_base_url: str = "https://api.openai.com/v1"
    model_api_key: str = ""
    chat_model: str = "gpt-4.1-mini"
    embedding_model: str = "text-embedding-3-small"
    embedding_dimension: int = Field(default=1536, ge=128, le=65536)
    rag_top_k: int = Field(default=6, ge=1, le=20)
    rag_max_context_chars: int = Field(default=18000, ge=1000, le=100000)

    max_upload_bytes: int = Field(default=10 * 1024 * 1024, ge=1024)
    github_token: str = ""
    github_api_url: str = "https://api.github.com"
    log_level: str = "INFO"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
