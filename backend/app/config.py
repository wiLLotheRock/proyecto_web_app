from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./studylock.db"

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    ia_model: str = "gpt-4o-mini"

    pixverse_api_key: str = ""
    pixverse_base_url: str = "https://app-api.pixverse.ai"

    unjbg_base_url: str = ""
    unjbg_login_url: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
