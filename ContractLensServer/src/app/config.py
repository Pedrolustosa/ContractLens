from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: Literal["local", "test", "production"] = "local"
    log_level: str = "INFO"
    database_url: str = "sqlite+aiosqlite:///./data/app.db"
    cors_origins: Annotated[list[str], NoDecode] = ["http://localhost:5173"]
    storage_dir: Path = Path("./data/storage")
    max_upload_mb: int = 20
    llm_provider: Literal["fake", "anthropic", "bedrock"] = "fake"
    llm_max_retries: int = 2
    llm_max_output_tokens: int = 4096
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = "claude-sonnet-5-5"
    bedrock_region: str = "us-east-1"
    bedrock_model_id: str = "anthropic.claude-sonnet-5-5-v1:0"
    analysis_part_max_chars: int = 12000
    secret_key: SecretStr | None = None
    access_token_expire_minutes: int = 60

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @model_validator(mode="after")
    def _require_secret_key(self) -> Self:
        if self.app_env == "production" and (
            self.secret_key is None or not self.secret_key.get_secret_value().strip()
        ):
            raise ValueError("SECRET_KEY is required when APP_ENV=production")
        if self.secret_key is None or not self.secret_key.get_secret_value().strip():
            if self.app_env == "test":
                self.secret_key = SecretStr("test-secret-key-not-for-production")
            elif self.app_env == "local":
                self.secret_key = SecretStr("local-dev-secret-key-change-me")
            else:
                raise ValueError("SECRET_KEY is required")
        return self

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def resolved_secret_key(self) -> str:
        assert self.secret_key is not None
        return self.secret_key.get_secret_value()


@lru_cache
def get_settings() -> Settings:
    return Settings()
