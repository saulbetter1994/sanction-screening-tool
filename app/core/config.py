from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://screening:screening@localhost:5432/screening"

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"

    # Anthropic
    anthropic_api_key: str = ""

    # OpenSanctions (self-hosted yente)
    opensanctions_api_url: str = "http://localhost:8000"
    opensanctions_api_key: str = ""

    # Auth
    secret_key: str = "change-me"
    api_key_prefix: str = "sk-scr-"
    access_token_expire_minutes: int = 60

    # Web Search
    brave_search_api_key: str = ""

    # Agent model config
    model_l1: str = "claude-haiku-4-5-20251001"
    model_l2: str = "claude-sonnet-4-6"
    model_report: str = "claude-haiku-4-5-20251001"
    model_mlro: str = "claude-sonnet-4-6"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
