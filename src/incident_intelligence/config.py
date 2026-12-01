
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Incident Intelligence"
    environment: str = "development"

    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4.1-mini"

    data_dir: str = "data"
    parquet_dir: str = "data/parquet"


settings = Settings()
