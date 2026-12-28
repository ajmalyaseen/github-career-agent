"""Shared application settings."""

from pydantic import Field, PositiveInt, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    frontend_origins: list[str] = ["http://localhost:8501", "http://127.0.0.1:8501"]
    session_secret: SecretStr = Field(min_length=32)
    session_https_only: bool = False
    chat_requests_per_minute: PositiveInt = 10
    checkpoint_db: str = "agent_checkpoints.sqlite3"
    app_title: str = "GitHub Career Agent"
    groq_api_key: SecretStr | None = None
    chat_model: str = "groq:openai/gpt-oss-20b"
    fallback_models: tuple[str, ...] = (
        "groq:openai/gpt-oss-20b",
        "groq:openai/gpt-oss-120b",
    )
    temperature: float = 0.2
    summary_trigger_tokens: PositiveInt = 12000
    summary_keep_messages: PositiveInt = 8

    github_base_url: str = "https://api.github.com"
    github_headers: dict[str, str] = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GitHub-Career-Agent",
    }
    github_timeout: float = Field(default=15, gt=0)
    repos_per_page: int = Field(default=100, ge=1, le=100)
    readme_max_chars: PositiveInt = 12000


# Read settings once. Environment variables take priority over .env values.
settings = Settings()
