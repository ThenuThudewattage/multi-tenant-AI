"""Application configuration."""

from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = "Agentic AI Orchestrator"
    app_version: str = "0.1.0"
    env: str = "development"
    debug: bool = True

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4

    # Database
    database_url: str = "postgresql+asyncpg://agentic_user:agentic_password@localhost:5432/agentic_ai"
    database_echo: bool = True

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_cache_ttl: int = 3600

    # Security
    secret_key: str = "your-super-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # LLM
    openai_api_key: Optional[str] = None
    llm_model: str = "gpt-4"

    # Logging
    log_level: str = "INFO"

    # Multi-tenancy
    enable_tenant_isolation: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
