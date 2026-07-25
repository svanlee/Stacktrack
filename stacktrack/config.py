from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="STACKTRACK_")

    database_url: str = "sqlite:///./stacktrack.db"
    anthropic_api_key: str | None = None
    spot_price_cache_seconds: int = 4 * 60 * 60


settings = Settings()
