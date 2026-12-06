"""Environment-based settings. No credentials have defaults; see .env.example."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PLACEHOLDER_PASSWORD = "change-me-local-only"  # noqa: S105 - the value we refuse


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RIVERLAB_", env_file=".env", extra="ignore")

    env: Literal["development", "test", "production"] = "development"
    database_url: PostgresDsn
    log_level: str = "INFO"
    # Comma-separated list. Empty by default: the frontend reaches the API via a same-origin proxy.
    cors_origins: str = ""
    # Upper bound on exact-equity work per request (tuple x runout evaluations).
    equity_exact_budget: int = Field(default=50_000_000, ge=1)
    equity_max_iterations: int = Field(default=2_000_000, ge=1)
    # GTOpen solves, queued in the database (ADR-0007): one solve at a time per worker.
    solver_enabled: bool = True
    # "embedded": a worker runs inside the API process; "external": run workers separately with
    # `python -m riverlab_api.worker` (as many as you like, on this or other machines).
    worker_mode: Literal["embedded", "external"] = "embedded"
    solver_max_memory_mb: int = Field(default=2048, ge=16)
    # 0 = use every CPU core.
    solver_threads: int = Field(default=0, ge=0, le=256)
    # Where solved trees are saved for browsing (each is roughly the solve's memory size).
    result_storage_dir: str = "data/solver-results"
    # Solved trees kept loaded in memory for browsing.
    result_cache_size: int = Field(default=2, ge=1, le=16)
    # Commands run when work starts / when the last work ends (e.g. termux-wake-lock and
    # termux-wake-unlock on Android). Empty = do nothing.
    wake_lock_command: str = ""
    wake_unlock_command: str = ""
    # Academy lesson files (see docs/academy.md); synced into the database at startup.
    academy_content_dir: str = "../content/academy"
    # Academy AI tutor (docs/academy-ai-tutor.md): Claude, through the Anthropic API. It needs an
    # API key (ANTHROPIC_API_KEY, read without the RIVERLAB_ prefix) and the learner's consent.
    tutor_enabled: bool = True
    anthropic_api_key: SecretStr | None = Field(default=None, validation_alias="ANTHROPIC_API_KEY")
    tutor_model: str = "claude-opus-5-5"
    tutor_effort: Literal["low", "medium", "high"] = "medium"

    @field_validator("anthropic_api_key", mode="before")
    @classmethod
    def _blank_key_is_no_key(cls, v: object) -> object:
        # `ANTHROPIC_API_KEY=` (as in .env.example, or passed through by Docker Compose) means none.
        return None if isinstance(v, str) and not v.strip() else v

    academy_sync_on_startup: bool = True

    @model_validator(mode="after")
    def _no_placeholder_credentials_in_production(self) -> "Settings":
        if self.env == "production" and PLACEHOLDER_PASSWORD in str(self.database_url):
            raise ValueError("RIVERLAB_DATABASE_URL still uses the .env.example placeholder password")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()  # values come from the environment
