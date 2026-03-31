"""Configuration management using pydantic-settings."""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="REDDIT_AGENT_",
        case_sensitive=False,
        extra="ignore",
    )

    # === Reddit API (required) ===
    reddit_client_id: str = Field(
        ...,
        description="Reddit OAuth2 client ID",
    )
    reddit_client_secret: SecretStr = Field(
        ...,
        description="Reddit OAuth2 client secret",
    )
    reddit_username: str = Field(
        ...,
        description="Reddit account username",
    )
    reddit_password: SecretStr = Field(
        ...,
        description="Reddit account password",
    )
    reddit_user_agent: str = Field(
        default="RedditResearchAgent/0.1.0 (by /u/researcher)",
        description="User agent string for Reddit API",
    )

    # === Storage ===
    database_path: Path = Field(
        default=Path.home() / ".reddit-research-agent" / "data" / "research.db",
        description="Path to SQLite database file",
    )
    cache_dir: Path = Field(
        default=Path.home() / ".reddit-research-agent" / "cache",
        description="Directory for diskcache storage",
    )
    export_dir: Path = Field(
        default=Path.home() / ".reddit-research-agent" / "exports",
        description="Directory for exported data (JSON/CSV)",
    )

    # === Cache TTLs (seconds) ===
    cache_ttl_hot: int = Field(
        default=300,
        description="TTL for hot/rising posts (5 minutes)",
    )
    cache_ttl_top: int = Field(
        default=3600,
        description="TTL for top posts (1 hour)",
    )
    cache_ttl_subreddit: int = Field(
        default=86400,
        description="TTL for subreddit metadata (24 hours)",
    )
    cache_ttl_search: int = Field(
        default=900,
        description="TTL for search results (15 minutes)",
    )

    # === Rate Limiting ===
    max_retries: int = Field(
        default=3,
        description="Maximum number of retry attempts for failed requests",
    )
    retry_base_delay: float = Field(
        default=1.0,
        description="Base delay in seconds for exponential backoff",
    )
    retry_max_delay: float = Field(
        default=60.0,
        description="Maximum delay in seconds between retries",
    )

    # === LLM Configuration (all optional) ===
    llm_provider: Literal["none", "ollama", "claude"] = Field(
        default="none",
        description="LLM provider to use for analysis",
    )
    ollama_host: str = Field(
        default="http://localhost:11434",
        description="Ollama API host URL",
    )
    ollama_model: str = Field(
        default="llama3.2",
        description="Ollama model name",
    )
    claude_api_key: SecretStr | None = Field(
        default=None,
        description="Claude API key",
    )
    claude_model: str = Field(
        default="claude-haiku-4-5-20251001",
        description="Claude model name",
    )

    # === API Server ===
    api_host: str = Field(
        default="0.0.0.0",
        description="FastAPI server host",
    )
    api_port: int = Field(
        default=8000,
        description="FastAPI server port",
    )

    # === Masumi Integration (future) ===
    masumi_enabled: bool = Field(
        default=False,
        description="Enable Masumi marketplace integration",
    )
    masumi_payment_service_url: str | None = Field(
        default=None,
        description="Masumi Payment Service URL",
    )
    masumi_api_key: SecretStr | None = Field(
        default=None,
        description="Masumi API key",
    )

    def model_post_init(self, __context) -> None:
        """Create necessary directories after initialization."""
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.export_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get the global settings instance (singleton pattern)."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
