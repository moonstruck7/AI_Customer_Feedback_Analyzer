"""Environment configuration settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_env: str = "development"
    secret_key: str = "change-me-in-production"
    database_url: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/feedback_analyzer"
    )
    llm_api_key: str = ""
    llm_model: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    alert_email_from: str = ""
    slack_webhook_url: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
