from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_version: str = "1.0.0"
    log_level: str = "INFO"
    redis_url: str = "redis://localhost:6379"
    gemini_api_key: str = ""
    spacy_model: str = "en_core_web_sm"
    st_model: str = "all-MiniLM-L6-v2"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]


settings = Settings()
